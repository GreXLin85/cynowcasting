"""'Ne kadar isabetli?' — Telegram uyarılarının sonuçları + canlı doğrulama özeti (GET /v1/accuracy).

Uyarı sonucu ("başlıyor" uyarıları, data/notify/alerts.jsonl), uyarı konumunun NEAR_KM çevresindeki
BAĞIMSIZ yer kanıtıyla — kendi radarımız değil:
  kullanıcı bildirimi (web/Telegram) · SYNOP saatlik ww · Netatmo h1
Pencere: [uyarı anı, ETA + LATE_MIN]. Islak kanıt → "tuttu"; kuru kanıt (bildirim "yok" ya da pencereyi
kapsayan tüm saatlik raporlar kuru) → "tutmadı"; kanıt yok → "doğrulanamadı"; pencere açık → "bekleniyor".
Zaman hatası (dk) = bildirilen başlangıç − ETA (yalnızca "başladı ~X dk önce" bildirimlerinden).
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone

import numpy as np

from cynowcast.config import DATA_DIR

ALERTS = DATA_DIR / "notify" / "alerts.jsonl"
NEAR_KM = 10.0
LATE_MIN = 30
WET_KINDS = {"rain", "start", "lighter", "heavier", "stopping"}


def _km(a, b, c, d) -> float:
    return math.hypot((a - c) * 111.0, (b - d) * 111.0 * math.cos(math.radians(a)))


def _t(s: str) -> datetime:
    return datetime.fromisoformat(s)


def _alerts() -> list[dict]:
    if not ALERTS.exists():
        return []
    return [json.loads(l) for l in ALERTS.read_text().splitlines() if l.strip()]


def _evidence(lat: float, lon: float, a: datetime, b: datetime, reports, synop, netatmo) -> tuple[list, list, float | None]:
    wet, dry, start_err_ref = [], [], None
    for r in reports:
        if _km(lat, lon, r["lat"], r["lon"]) > NEAR_KM:
            continue
        te = _t(r["t_event"]) if r.get("t_event") else _t(r["t_report"])
        if a <= te <= b + timedelta(minutes=30):
            (wet if r["kind"] in WET_KINDS else dry if r["kind"] == "dry" else []).append(("bildirim", r["kind"]))
            if r["kind"] == "start" and r.get("t_event"):
                start_err_ref = _t(r["t_event"])
    for s in synop:
        if _km(lat, lon, s["lat"], s["lon"]) > NEAR_KM or s["wet"] is None:
            continue
        T = _t(s["t"])
        if T - timedelta(hours=1) < b and T > a:  # (T−60, T] pencereyle kesişiyor
            (wet if s["wet"] else dry).append(("SYNOP", s["sid"]))
    for n in netatmo:
        if _km(lat, lon, n["lat"], n["lon"]) > NEAR_KM:
            continue
        T = datetime.fromtimestamp(n["t"], timezone.utc)
        if T - timedelta(hours=1) < b and T > a:
            (wet if n["h1"] > 0.05 else dry).append(("Netatmo", n["sid"]))
    return wet, dry, start_err_ref


def alert_outcomes(now: datetime | None = None) -> list[dict]:
    from cynowcast.verify.ground import SYNOP_STATIONS, load_synop
    from cynowcast.verify.user_reports import load as load_reports
    now = now or datetime.now(timezone.utc)
    alerts = [x for x in _alerts() if x.get("kind") == "start" and x.get("eta")]
    if not alerts:
        return []
    reports = load_reports()
    synop = [{**s, "lat": SYNOP_STATIONS[s["sid"]][1], "lon": SYNOP_STATIONS[s["sid"]][2]}
             for s in load_synop() if s["sid"] in SYNOP_STATIONS]
    t_first = min(_t(x["t"]) for x in alerts) - timedelta(hours=1)
    netatmo = []
    for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
        if p.stem < f"{t_first:%Y%m%d}":
            continue
        for l in p.read_text().splitlines():
            q = json.loads(l)
            if q.get("h1") is None:
                continue
            T = q["t"]
            if abs(T - round(T / 3600) * 3600) <= 360:  # saat başı h1
                netatmo.append(q)
    # sonraki "update" uyarıları ETA'yı değiştirir
    updates = [x for x in _alerts() if x.get("kind") == "update" and x.get("eta")]
    out = []
    for al in alerts:
        a = _t(al["t"])
        eta = _t(al["eta"])
        upd = [u for u in updates if a < _t(u["t"]) <= eta + timedelta(minutes=LATE_MIN)]
        eta_final = _t(upd[-1]["eta"]) if upd else eta
        b = eta_final + timedelta(minutes=LATE_MIN)
        wet, dry, ref = _evidence(al["lat"], al["lon"], a, b, reports, synop, netatmo)
        if wet:
            res = "tuttu"
        elif now < b or (not dry and now < b + timedelta(minutes=70)):  # saatlik raporlar için pay
            res = "bekleniyor"
        elif dry:
            res = "tutmadı"
        else:
            res = "doğrulanamadı"
        err = round((ref - eta_final).total_seconds() / 60) if ref else None
        out.append({"t": al["t"], "eta": eta_final.isoformat(), "max_p": al.get("max_p"), "result": res,
                    "timing_err_min": err, "evidence": sorted({w[0] for w in wet} | {d[0] for d in dry}),
                    "msg": al.get("msg", "").split("\n")[0]})
    return out[::-1]


def summary() -> dict:
    al = alert_outcomes()
    cnt = {k: sum(1 for x in al if x["result"] == k) for k in ("tuttu", "tutmadı", "doğrulanamadı", "bekleniyor")}
    errs = [x["timing_err_min"] for x in al if x["timing_err_min"] is not None]
    rep = DATA_DIR / "verify" / "report.json"
    live = json.loads(rep.read_text()) if rep.exists() else None
    reg = DATA_DIR / "cache" / "calibration_regional.json"
    return {"alerts": al[:30], "alert_counts": cnt,
            "timing": {"n": len(errs), "median_min": float(np.median(errs)) if errs else None,
                       "mae_min": round(float(np.mean(np.abs(errs))), 1) if errs else None},
            "live": live, "regional_calibration": json.loads(reg.read_text()) if reg.exists() else None}
