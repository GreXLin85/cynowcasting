"""cynowcast HTTP API (FastAPI).

  uv run uvicorn cynowcast.service.api:app --port 8000

GET /v1/forecast?lat=35.336&lon=33.318   nokta tahmini (61 dk seri + olaylar + metin)
GET /v1/status                           son ürün, veri yaşı, toplayıcı durumu
GET /v1/frames                           harita kareleri listesi + bounds
GET /v1/frames/{name}                    PNG
GET /v1/history/sites                    geçmiş sorgusu: noktalar + kayıtlı günler
GET /v1/history?site=girne&date=2026-12-22  o gün o noktanın tüm tahminleri + radar + yer gözlemi
POST /v1/reports                         kullanıcı yağış bildirimi (X-Report-Key başlığı gerekir)
GET  /v1/reports                         son bildirimler (anahtar ile)
DELETE /v1/reports/{id}                  bildirimi geri al (anahtar ile)
"""
from __future__ import annotations

import hmac
import json
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR, GIRNE, RADARS
from cynowcast.point.events import extract_events, intensity_class, point_series
from cynowcast.qc.geometry import ELEVATIONS, radar_lookup

LATEST = DATA_DIR / "products" / "latest"
app = FastAPI(title="cynowcast", version="0.1")
_lock = threading.Lock()
_cache: dict = {"t0": None}


def _load() -> dict:
    meta_p = LATEST / "meta.json"
    if not meta_p.exists():
        raise HTTPException(503, "henüz ürün yok")
    meta = json.loads(meta_p.read_text())
    with _lock:
        if _cache["t0"] != meta["t0"]:
            e = np.load(LATEST / "ens.npz")
            n = np.load(LATEST / "now.npz")
            rain = n["rain"].astype(np.float32)
            rain[rain < 0] = np.nan
            _cache.update(t0=meta["t0"], meta=meta, ens=e["ens"].astype(np.float32),
                          rn=e["rn"].astype(np.float32) if "rn" in e.files else None,
                          obs=e["obs"].astype(np.float32), now=rain, now_obs=n["obs"].astype(bool),
                          dir=Path(LATEST).resolve())
        return dict(_cache)


def _age_min(meta: dict) -> float:
    t0 = datetime.fromisoformat(meta["t0"])
    return (datetime.now(timezone.utc) - t0).total_seconds() / 60.0


HIGH_BEAM_M = 3000  # m — bu yüksekliğin üstündeki ışınla görülen noktalarda güven düşürülür


def radar_view(lat: float, lon: float) -> dict | None:
    """Noktayı kompozitte temsil eden radar ve ışın (ADR-002: LCA öncelikli; PFO yalnızca LCA görmüyorsa)."""
    i, j = GRID.index(lat, lon)
    if not (0 <= i < GRID.n and 0 <= j < GRID.n):
        return None
    for r in RADARS:  # sıra = öncelik (LCA, PFO)
        L = radar_lookup(r)
        for k, el in enumerate(ELEVATIONS):
            h = float(L[f"h{k}"][i, j])
            if L[f"cbb{k}"][i, j] < 0.5 and h < 5000:
                return {"radar": r, "elevation_deg": round(el, 2), "beam_height_m": round(h),
                        "distance_km": round(float(L["dist"][i, j]) / 1000, 1),
                        "blockage": round(float(L[f"cbb{k}"][i, j]), 2)}
    return None


@app.get("/v1/forecast")
def get_forecast(lat: float = Query(GIRNE[0], ge=-90, le=90), lon: float = Query(GIRNE[1], ge=-180, le=180)):
    c = _load()
    meta = c["meta"]
    gi, gj = GRID.index(lat, lon)
    i, j = gi - meta["grid"]["crop_i0"], gj - meta["grid"]["crop_j0"]
    h, w = c["now"].shape
    age = _age_min(meta)
    base = {"location": {"lat": lat, "lon": lon}, "t0": meta["t0"], "data_age_min": round(age, 1),
            "radar_view": radar_view(lat, lon), "method": meta["method"], "n_ens": meta["n_ens"],
            "blend": meta.get("blend")}
    if not (0 <= i < h and 0 <= j < w):
        return {**base, "status": "out_of_area", "headline": "Bu konum kapsama dışında",
                "subline": "cynowcast yalnızca Kıbrıs ve çevresi için tahmin yapar."}
    shift = float(min(max(age, 0.0), max(meta["lead_min"]) - 60))
    s = point_series(c["ens"], c["obs"], np.array(meta["lead_min"], float), c["now"], c["now_obs"], i, j,
                     shift_min=shift, thr=float(meta.get("p_thr_mm_h", 0.1)), rn=c["rn"])
    # Bölgesel şiddet kalibrasyonu (EXP-016): yalnızca şiddet; P ham eşikle hesaplandı, değişmez
    from cynowcast.calibration_regional import factor as reg_factor
    k = reg_factor(lat, float(meta.get("calibration_offset_db", 0.0)))
    if abs(k - 1.0) > 1e-3:
        s.r_p10, s.r_p50, s.r_p90 = s.r_p10 * k, s.r_p50 * k, s.r_p90 * k
    base["intensity_factor"] = round(k, 3)
    # Son taramada çevredeki yağış oranı (kaydırılmamış): bot "şu an yağıyor" için kullanır (EXP-018)
    s0 = point_series(c["ens"][:, :1], c["obs"][:1], np.array(meta["lead_min"][:1], float), c["now"], c["now_obs"], i, j,
                      thr=float(meta.get("p_thr_mm_h", 0.1)))
    base["p_radar"] = round(float(s0.p_rain[0]), 3)
    base["radar_class"] = intensity_class(float(s0.r_p50[0]) * k)
    sm = extract_events(s, age)
    rv = base["radar_view"]
    if sm.status != "no_data" and rv and rv["beam_height_m"] > HIGH_BEAM_M:
        # Yüksek ışın: sığ yağış kaçabilir (ADR-002) → güveni bir kademe düşür
        sm.confidence = {"yüksek": "orta", "orta": "düşük"}.get(sm.confidence, sm.confidence)
        sm.subline = (sm.subline + " · " if sm.subline else "") + "Radar bu noktayı yüksekten görüyor"
    series = [{"min": int(m), "p": round(float(p), 3), "p10": round(float(a), 2), "p50": round(float(b), 2),
               "p90": round(float(d), 2), "observed": round(float(o), 2)}
              for m, p, a, b, d, o in zip(s.minutes, s.p_rain, s.r_p10, s.r_p50, s.r_p90, s.observed)]
    bars = []
    for k in range(12):
        seg = slice(5 * k, 5 * k + 6)
        p = float(s.p_rain[seg].mean())
        bars.append({"start_min": 5 * k, "p": round(p, 2),
                     "mm_h": round(float(s.r_p50[seg].max()) if p >= 0.5 else float(s.r_p90[seg].max()) * p, 2)})
    try:
        from cynowcast.lightning import near as lightning_near
        lt = lightning_near(lat, lon)
    except Exception:
        lt = None
    return {**base, **sm.to_dict(), "series": series, "bars": bars, "lightning": lt}


@app.get("/v1/accuracy")
def accuracy():
    """'Ne kadar isabetli?' — uyarı sonuçları (bağımsız yer kanıtı) + canlı doğrulama özeti. Konum içermez."""
    from cynowcast.verify.accuracy import summary
    return summary()


@app.get("/v1/history/sites")
def history_sites():
    from cynowcast.verify import history
    return {"sites": history.sites(), "days": history.days(), "default": "girne"}


@app.get("/v1/history")
def history_day(site: str = Query("girne", max_length=80), date: str = Query(..., min_length=10, max_length=10)):
    from cynowcast.verify import history
    try:
        return history.query(site, date)
    except KeyError:
        raise HTTPException(404, "bilinmeyen nokta") from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from e


@app.get("/v1/status")
def status():
    out = {"now": datetime.now(timezone.utc).isoformat()}
    try:
        c = _load()
        m = c["meta"]
        out.update(t0=m["t0"], data_age_min=round(_age_min(m), 1), method=m["method"], radars=m["radars"],
                   calibration_offset_db=m["calibration_offset_db"], compute_seconds=m["compute_seconds"])
    except HTTPException:
        out["t0"] = None
    man = DATA_DIR / "manifest.jsonl"
    if man.exists():
        last = man.read_text().strip().splitlines()[-1]
        out["last_ingest"] = json.loads(last).get("fetched_at")
    return out


@app.get("/v1/frames")
def frames():
    c = _load()
    m = c["meta"]
    return {"t0": m["t0"], "bounds": m["bounds_lonlat"],
            "frames": [{**f, "url": f"/v1/frames/{f['file']}?t={m['t0']}"} for f in m["frames"]]}


@app.get("/v1/frames/{name}")
def frame_png(name: str):
    if "/" in name or ".." in name or not name.endswith(".png"):
        raise HTTPException(400, "geçersiz ad")
    c = _load()
    p = c["dir"] / "frames" / name
    if not p.exists():
        raise HTTPException(404, "yok")
    return FileResponse(p, media_type="image/png", headers={"Cache-Control": "public, max-age=600"})


# ---------------------------------------------------------------- kullanıcı bildirimleri
KEY_FILE = Path(os.path.expanduser("~/.config/cynowcast/report.env"))
RATE_MAX, RATE_WIN_S = 30, 3600
_rate: list[float] = []


def _check_key(key: str | None) -> None:
    want = None
    if KEY_FILE.exists():
        for line in KEY_FILE.read_text().splitlines():
            if line.startswith("REPORT_KEY="):
                want = line.split("=", 1)[1].strip().strip('"')
    if not want or not key or not hmac.compare_digest(want, key):
        raise HTTPException(403, "geçersiz anahtar")


class ReportIn(BaseModel):
    lat: float = Field(ge=34.0, le=36.5)
    lon: float = Field(ge=31.5, le=35.5)
    kind: str
    when_min: int | None = Field(default=None, ge=0, le=120)
    intensity: str | None = None
    note: str | None = Field(default=None, max_length=200)


@app.post("/v1/reports")
def post_report(body: ReportIn, x_report_key: str | None = Header(default=None)):
    from cynowcast.verify import user_reports
    _check_key(x_report_key)
    now = time.time()
    _rate[:] = [t for t in _rate if now - t < RATE_WIN_S]
    if len(_rate) >= RATE_MAX:
        raise HTTPException(429, "çok fazla bildirim")
    try:
        rec = user_reports.record(body.lat, body.lon, body.kind, body.when_min, body.intensity, body.note)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    _rate.append(now)
    return {"id": rec["id"], "t_report": rec["t_report"], "t_event": rec["t_event"], "n_snapshots": len(rec["snapshots"])}


@app.get("/v1/reports")
def get_reports(limit: int = Query(10, ge=1, le=50), x_report_key: str | None = Header(default=None)):
    from cynowcast.verify import user_reports
    _check_key(x_report_key)
    return {"reports": user_reports.recent(limit)}


@app.delete("/v1/reports/{rid}")
def delete_report(rid: str, x_report_key: str | None = Header(default=None)):
    from cynowcast.verify import user_reports
    _check_key(x_report_key)
    if not rid.isalnum() or not user_reports.delete(rid):
        raise HTTPException(404, "yok")
    return {"deleted": rid}
