"""Kullanıcı yağış bildirimleri — Girne'de yer gözlemi açığını kapatan, dakika çözünürlüklü doğrulama kaynağı.

Bildirim türleri (kind):
  dry       yağmur yok                    rain      yağıyor (+ şiddet)
  start     başladı (+ ne zaman)          stop      durdu (+ ne zaman)
  lighter   hafifledi                     heavier   şiddetlendi
  stopping  diniyor (bitmek üzere)
Şiddet: drizzle (çisenti) | light | moderate | heavy (sağanak). Zaman: when_min (0 = şimdi; null = bilmiyorum).

Kayıt anında, elde tutulan son ürünlerin (~2 saat, run._cleanup keep=12) bildirim noktasındaki tahminleri
"snapshot" olarak saklanır. Böylece "başladı / durdu" anına göre başlama-durma zamanı hatası, ürünler
silindikten sonra da hesaplanabilir (evaluate()).
Dosya: data/verify/reports.jsonl (konum yalnızca yerelde; dışarı gönderilmez).
"""
from __future__ import annotations

import json
import secrets
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR

FILE = DATA_DIR / "verify" / "reports.jsonl"
PRODUCTS = DATA_DIR / "products"
KINDS = {"dry", "rain", "start", "stop", "lighter", "heavier", "stopping"}
INTENSITIES = {"drizzle", "light", "moderate", "heavy"}
WHEN_MAX = 120
P_EVENT = 0.5           # arayüzdeki "başlıyor" olayıyla aynı orta eşik
WET_AFTER = {"rain", "start", "lighter", "heavier", "stopping"}   # bildirim anından sonra ıslak
_lock = threading.Lock()


def _snapshots(lat: float, lon: float) -> list[dict]:
    """Elde tutulan her ürün için bu noktada t0'dan itibaren 0..60 dk P serisi ve olaylar."""
    from cynowcast.point.events import extract_events, point_series

    gi, gj = GRID.index(lat, lon)
    out = []
    for d in sorted(p for p in PRODUCTS.iterdir() if p.is_dir() and not p.is_symlink() and p.name[0].isdigit()):
        try:
            meta = json.loads((d / "meta.json").read_text())
            i, j = gi - meta["grid"]["crop_i0"], gj - meta["grid"]["crop_j0"]
            e = np.load(d / "ens.npz")
            n = np.load(d / "now.npz")
            rain = n["rain"].astype(np.float32)
            rain[rain < 0] = np.nan
            if not (0 <= i < rain.shape[0] and 0 <= j < rain.shape[1]):
                continue
            s = point_series(e["ens"].astype(np.float32), e["obs"].astype(np.float32), np.array(meta["lead_min"], float),
                             rain, n["obs"].astype(bool), i, j, thr=float(meta.get("p_thr_mm_h", 0.1)),
                             rn=e["rn"].astype(np.float32) if "rn" in e.files else None)
            sm = extract_events(s, 0.0)
            out.append({"t0": meta["t0"], "p": [round(float(x), 3) for x in s.p_rain[:61]],
                        "raining_now": sm.raining_now, "status": sm.status,
                        "events": [{"kind": ev.kind, "likely": ev.likely} for ev in sm.events]})
        except Exception:  # bozuk/yarım ürün: atla
            continue
    return out


def record(lat: float, lon: float, kind: str, when_min: int | None = None, intensity: str | None = None,
           note: str | None = None, now: datetime | None = None) -> dict:
    if kind not in KINDS:
        raise ValueError("geçersiz tür")
    if intensity is not None and intensity not in INTENSITIES:
        raise ValueError("geçersiz şiddet")
    if when_min is not None and not (0 <= when_min <= WHEN_MAX):
        raise ValueError("geçersiz zaman")
    now = now or datetime.now(timezone.utc)
    t_event = now - timedelta(minutes=when_min) if when_min is not None else None
    rec = {"id": secrets.token_hex(6), "t_report": now.isoformat(), "t_event": t_event.isoformat() if t_event else None,
           "when_min": when_min, "kind": kind, "intensity": intensity, "lat": round(lat, 4), "lon": round(lon, 4),
           "note": (note or "")[:200] or None, "snapshots": _snapshots(lat, lon)}
    with _lock:
        FILE.parent.mkdir(parents=True, exist_ok=True)
        with FILE.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def load() -> list[dict]:
    if not FILE.exists():
        return []
    return [json.loads(l) for l in FILE.read_text().splitlines() if l.strip()]


def delete(rid: str) -> bool:
    with _lock:
        recs = load()
        keep = [r for r in recs if r["id"] != rid]
        if len(keep) == len(recs):
            return False
        tmp = FILE.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep))
        tmp.replace(FILE)
        return True


def recent(n: int = 10) -> list[dict]:
    return [{k: r[k] for k in ("id", "t_report", "t_event", "when_min", "kind", "intensity")} for r in load()[-n:]][::-1]


# ---------------------------------------------------------------- değerlendirme
def _t(s: str) -> datetime:
    return datetime.fromisoformat(s)


def _p_at(snap: dict, t: datetime) -> float | None:
    m = int(round((t - _t(snap["t0"])).total_seconds() / 60))
    return snap["p"][m] if 0 <= m < len(snap["p"]) else None


def _first_cross(snap: dict, up: bool) -> int | None:
    for m, p in enumerate(snap["p"]):
        if (p >= P_EVENT) if up else (p < P_EVENT):
            return m
    return None


def evaluate(reports: list[dict] | None = None) -> dict:
    """Bildirimlere göre: (1) şimdiki durum (radar analizi), (2) önceden verilmiş tahminin P'si,
    (3) başlama/durma zamanı hatası (tahmin − bildirilen, dk; + = tahmin geç)."""
    reports = load() if reports is None else reports
    now_tab = {"hit": 0, "miss": 0, "false": 0, "correct_dry": 0}
    fc_tab = {"hit": 0, "miss": 0, "false": 0, "correct_dry": 0}
    onset, stop = [], []
    for r in reports:
        snaps = [s for s in r.get("snapshots", []) if s.get("status") != "no_data"]
        tr = _t(r["t_report"])
        user_wet = r["kind"] in WET_AFTER
        # (1) şimdiki durum: bildirimden önceki en yeni ürün (≤ 20 dk eski)
        prev = [s for s in snaps if timedelta(0) <= tr - _t(s["t0"]) <= timedelta(minutes=20)]
        if prev and prev[-1]["raining_now"] is not None:
            rw = bool(prev[-1]["raining_now"])
            now_tab["hit" if rw and user_wet else "miss" if user_wet else "false" if rw else "correct_dry"] += 1
        # (2) bildirim anı için 10–60 dk önce verilmiş tahminler
        for s in snaps:
            lead = (tr - _t(s["t0"])).total_seconds() / 60
            p = _p_at(s, tr)
            if p is None or not 10 <= lead <= 60:
                continue
            fw = p >= P_EVENT
            fc_tab["hit" if fw and user_wet else "miss" if user_wet else "false" if fw else "correct_dry"] += 1
        # (3) zamanlama
        if r["kind"] in ("start", "stop") and r.get("t_event"):
            te = _t(r["t_event"])
            for s in snaps:
                lead = (te - _t(s["t0"])).total_seconds() / 60
                if not 5 <= lead <= 60:
                    continue
                if r["kind"] == "start" and not s["raining_now"]:
                    m = _first_cross(s, up=True)
                    onset.append({"lead": round(lead), "err": None if m is None else round(m - lead)})
                if r["kind"] == "stop" and s["raining_now"]:
                    m = _first_cross(s, up=False)
                    stop.append({"lead": round(lead), "err": None if m is None else round(m - lead)})

    def tim(rows):
        errs = [x["err"] for x in rows if x["err"] is not None]
        return {"n": len(rows), "missed": sum(x["err"] is None for x in rows),
                "median_err_min": float(np.median(errs)) if errs else None,
                "mae_min": round(float(np.mean(np.abs(errs))), 1) if errs else None}

    return {"n_reports": len(reports), "radar_now": now_tab, "forecast_10_60": fc_tab,
            "onset": tim(onset), "stop": tim(stop)}


if __name__ == "__main__":  # python -m cynowcast.verify.user_reports
    print(json.dumps(evaluate(), indent=1, ensure_ascii=False))
