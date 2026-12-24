"""EXP-018: Telegram uyarı mantığını kayıtlı tahminlerle (verify/fc, site=girne) yeniden oynat, Girne ölçeriyle karşılaştır.

Seri 5 dk'lık kayıttan ara değerlenir; ürün anı = t0 + 7,5 dk (canlı uyarılarda ölçülen 6,6–8,7 dk).
Gerçek: Weather Underground IKYRENIA2 tablosu, 15 dk satırlar (sayfadan elle okundu), yerel saat.
Kullanım (engine/): uv run python ../experiments/exp018_bot_replay.py [karar modülü yolu] [-v]
"""
import importlib.util, json, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.point.events import PointSeries, extract_events, intensity_class

K = 0.76  # kuzey şiddet çarpanı (EXP-016, 2026-12-16 değeri)
TZ = ZoneInfo("Europe/Nicosia")
GAUGE = {  # gün: [(satır saati, mm/sa)]
    13: "20:34 3.6,21:04 3,21:19 3,21:34 4.8,21:49 1.8,22:04 4.8",
    14: "03:19 7.2,04:04 1.8,10:19 1.2,10:34 1.8,11:34 3,11:49 3,12:04 3",
    15: "01:34 1.8,01:49 3,02:04 4.8,02:19 1.2,02:34 36.6,02:49 13.8,03:04 15.6,03:19 1.8,03:49 1.2,04:49 1.8,05:19 1.2,15:49 1.8,16:04 3,16:19 1.8",
    16: "03:04 3,03:19 1.2,03:34 1.8,06:04 1.8,06:19 3,06:34 18.6,06:49 10.8",
}
WET = [(datetime(2026, 12, d, int(x[:2]), int(x[3:5]), tzinfo=TZ), float(x.split()[1])) for d, v in GAUGE.items() for x in v.split(",")]


def wet_between(a, b):
    """(a, b] ile kesişen 15 dk satırlarının en yüksek şiddeti (yoksa 0)."""
    return max([r for t, r in WET if t > a and t - timedelta(minutes=15) < b], default=0.0)


def episodes(gap=45):
    out = []
    for t, r in WET:
        if out and (t - out[-1][1]).total_seconds() / 60 <= gap:
            out[-1][1] = t; out[-1][2] = max(out[-1][2], r)
        else:
            out.append([t, t, r])
    return [(a - timedelta(minutes=15), b, r) for a, b, r in out]


def forecasts():
    rows = {}
    for p in sorted((DATA_DIR / "verify/fc").glob("202612*.jsonl")):
        for l in p.read_text().splitlines():
            q = json.loads(l)
            if q["site"] == "girne" and "2026-12-13T12" <= q["t0"] < "2026-12-16T08":
                rows[q["t0"]] = q
    m5, m = np.arange(0, 61, 5.0), np.arange(61.0)
    for t0, q in sorted(rows.items()):
        age = 7.5
        f = lambda k: np.interp(m + age, m5, np.array(q[k], float))
        q50 = f("q50") * K
        s = PointSeries(m, f("P"), q50 * 0, q50, q50, f("obs"))
        sm = extract_events(s, age)
        yield datetime.fromisoformat(t0) + timedelta(minutes=age), {**sm.to_dict(), "t0": t0, "p_radar": q["P"][0],
                                                                      "radar_class": intensity_class(q["q50"][0] * K)}


def main():
    path = next((a for a in sys.argv[1:] if a.endswith(".py")), None)
    if path:
        sp = importlib.util.spec_from_file_location("eski", path); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    else:
        from cynowcast.notify import telegram as mod
    ep, log = {"state": "dry"}, []
    for now, fc in forecasts():
        ep, msg, _, kind = mod.decide(ep, fc, now)
        if msg:
            log.append((now.astimezone(TZ), kind, ep.get("eta") if kind in ("start", "update") else ep.get("stop_eta"), msg))
    eps = episodes()
    bad_stop = bad_cancel = false = 0
    for n, (t, kind, eta, msg) in enumerate(log):
        note = ""
        if kind == "start" and n + 1 < len(log) and log[n + 1][1] == "update":
            eta = log[n + 1][2]  # uyarı güncellendi: son söylenen saat esas
        if kind in ("start", "started", "resume"):
            e = datetime.fromisoformat(eta) if kind == "start" and eta else t
            ok = wet_between(t - timedelta(minutes=15), e + timedelta(minutes=45)); false += not ok; note = "" if ok else "← YANLIŞ ALARM"
        if kind in ("stopping", "stopped"):
            e = datetime.fromisoformat(eta) if kind == "stopping" else t
            r = wet_between(e + timedelta(minutes=15), e + timedelta(minutes=75)); nxt = [k for u, k, *_ in log if t < u <= e + timedelta(minutes=75) and k in ("continuing", "resume", "start", "started", "heavier")]
            if r: note = f"← sonrasında {r} mm/sa" + (" (yeniden haber verildi)" if nxt else " HABERSİZ"); bad_stop += not nxt
        if kind == "cancel" and wet_between(t - timedelta(minutes=10), t + timedelta(minutes=30)):
            note = "← İPTAL YANLIŞ"; bad_cancel += 1
        print(f"{t:%d %H:%M} {kind:10s} {msg.splitlines()[0][:105]} {note}")
    cov = [(a, b, r, next((t for t, k, e, _ in log if a - timedelta(minutes=45) <= (datetime.fromisoformat(e) if k in ("start", "update") and e else t) <= b and k in ("start", "update", "started", "resume", "continuing", "heavier")), None)) for a, b, r in eps]
    print("\nyağış olayları:")
    for a, b, r, t in cov:
        print(f"  {a:%d %H:%M}–{b:%H:%M} en çok {r:4.1f} mm/sa → ilk haber {t:%H:%M} ({(t - a).total_seconds() / 60:+.0f} dk)" if t else f"  {a:%d %H:%M}–{b:%H:%M} en çok {r:4.1f} mm/sa → HABER YOK")
    print(f"\nmesaj {len(log)} · haber verilen olay {sum(c[3] is not None for c in cov)}/{len(cov)} · yanlış alarm {false} · yanlış iptal {bad_cancel} · düzeltilmeyen 'diniyor' {bad_stop}")


main()
