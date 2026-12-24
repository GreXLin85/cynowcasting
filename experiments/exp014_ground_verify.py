"""EXP-014: radar analizi ve tahmin, yer gözlemine (SYNOP ww, 14 Kıbrıs istasyonu) karşı.

Her saatlik rapor (T, istasyon, ıslak/kuru: son ~1 saatte yağış) için:
  radar   : (T−60, T] karelerinde istasyonun 2 km çevresinde ham R ≥ 0.1 mm/h var mı
  tahmin  : t0 = T−60 dk'dan önceki son kare; operasyonel yol (STEPS 20 üye + RainNet karması,
            point_series) → P_saat = max_{0..60 dk} P   (saf STEPS de saklanır)
  persist : t0'da istasyonun 2 / 10 km çevresinde yağış var mı (0/1)
Girdi: data/modal/frames_priority.npz, data/verify/synop.jsonl
Önbellek: experiments/results/exp014_fc.npz (tahminler; yeniden koşmada atlanır)
Kullanım (engine/ içinden): uv run python ../experiments/exp014_ground_verify.py
"""
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter

from cynowcast.calibration import current_offset_db
from cynowcast.composite.grid import GRID
from cynowcast.composite.series import dbz_to_rain
from cynowcast.config import DATA_DIR, ENGINE
from cynowcast.nowcast import blend
from cynowcast.nowcast.methods import DT_S, forecast
from cynowcast.point.events import _disk, point_series
from cynowcast.verify.ground import SYNOP_STATIONS, load_synop

R_ = Path(__file__).resolve().parent / "results"
CACHE = R_ / "exp014_fc.npz"
d = np.load(DATA_DIR / "modal/frames_priority.npz")
TIMES = np.array([datetime.fromisoformat(t) for t in d["times"]])
TS = np.array([t.timestamp() for t in TIMES])
print("kareler", len(TIMES), TIMES[0], TIMES[-1], flush=True)
DBZ = d["dbz"]  # float16, ~216 MB; yağış kare kare hesaplanır (bellek: EXP-014 notu)
_RC = {}


def rain(k):
    if k not in _RC:
        if len(_RC) > 16:
            _RC.pop(next(iter(_RC)))
        _RC[k] = dbz_to_rain(DBZ[k].astype(np.float32), *ENGINE["zr"])
    return _RC[k]


IJ = {s: GRID.index(lat, lon) for s, (_, lat, lon) in SYNOP_STATIONS.items()}
obs = [r for r in load_synop() if r["wet"] is not None]
obs = [r for r in obs if TS[0] + 3600 * 1.2 <= datetime.fromisoformat(r["t"]).timestamp() <= TS[-1]]
print("rapor", len(obs), "ıslak", sum(r["wet"] for r in obs), flush=True)

# ---- tahminler: her T için t0 = T−60 dk'dan önceki son kare
off = current_offset_db()
cal = 10 ** (off / (10 * ENGINE["zr"][1]))
lead_min = np.arange(ENGINE["lead_step_min"], 60 + 1e-6, ENGINE["lead_step_min"])
leads = list(lead_min / (DT_S / 60))


def t0_index(T):
    k = np.searchsorted(TS, T.timestamp() - 3600, side="right") - 1
    return k if k >= 3 and T.timestamp() - 3600 - TS[k] < 900 else None


need = sorted({t0_index(datetime.fromisoformat(r["t"])) for r in obs} - {None})
cache = dict(np.load(CACHE, allow_pickle=True)["fc"].item()) if CACHE.exists() else {}
todo = [k for k in need if k not in cache]
print("tahmin gereken t0", len(need), "önbellekte", len(need) - len(todo), flush=True)
for n, k in enumerate(todo):
    t = time.time()
    hist = np.stack([rain(x) for x in range(k - ENGINE["n_hist"] + 1, k + 1)])
    gaps = np.flatnonzero(np.diff(TS[k - ENGINE["n_hist"] + 1:k + 1]) > 900)
    if gaps.size:
        hist = hist[gaps[-1] + 1:]
    res = {}
    wet_any = hist.shape[0] >= 3 and np.nanmean(np.nan_to_num(hist[-1]) >= 0.1) > 1e-4
    if wet_any:
        fc = forecast(ENGINE["method"], hist, leads, motion=ENGINE["motion"], n_ens=ENGINE["n_ens"],
                      t0=TIMES[k], scale=ENGINE.get("scale", 1))
        ens = fc.ens * cal
        rn = blend.rn_fields(hist, lead_min) if hist.shape[0] >= 4 else None
        now = np.nan_to_num(hist[-1]) * cal
        now_obs = ~np.isnan(hist[-1])
        for s, (i, j) in IJ.items():
            kw = dict(thr=0.1 * cal)
            p_b = point_series(ens, fc.obs, lead_min, now, now_obs, i, j, rn=rn, **kw).p_rain if rn is not None else None
            p_s = point_series(ens, fc.obs, lead_min, now, now_obs, i, j, **kw).p_rain
            res[s] = (p_b if p_b is not None else p_s, p_s)
    cache[k] = res
    print(f"{n + 1}/{len(todo)} {TIMES[k]:%m-%d %H:%M} yağış={wet_any} {time.time() - t:.0f}s", flush=True)
    if n % 5 == 4 or n == len(todo) - 1:
        np.savez_compressed(CACHE, fc=np.array(cache, dtype=object))

# ---- eşleştirme
rows = []
for r in obs:
    T = datetime.fromisoformat(r["t"])
    s = r["sid"]
    i, j = IJ[s]
    win = np.flatnonzero((TS > T.timestamp() - 3600) & (TS <= T.timestamp()))
    if not len(win):
        continue
    vals = [maximum_filter(np.nan_to_num(rain(x), nan=-1), footprint=_disk(2))[i, j] for x in win]
    cov = [not np.isnan(rain(x)[i, j]) for x in win]
    if not any(cov):
        continue
    k = t0_index(T)
    if k is None:
        continue
    f = cache.get(k, {})
    pb, ps = f.get(s, (np.zeros(61), np.zeros(61)))
    now = np.nan_to_num(rain(k), nan=0)
    rows.append(dict(sid=s, t=r["t"], y=int(r["wet"]), radar=int(max(vals) >= 0.1),
                     p_blend=float(np.max(pb)), p_steps=float(np.max(ps)),
                     pers2=int(maximum_filter(now, footprint=_disk(2))[i, j] >= 0.1),
                     pers10=int(maximum_filter(now, footprint=_disk(10))[i, j] >= 0.1)))
print("eşleşen rapor", len(rows), "ıslak", sum(x["y"] for x in rows), flush=True)


def scores(sel, key, thr=0.5):
    y = np.array([x["y"] for x in sel]); p = np.array([x[key] for x in sel], float)
    f = p >= thr
    h, m, fa = int((f & (y == 1)).sum()), int((~f & (y == 1)).sum()), int((f & (y == 0)).sum())
    bs = float(((p - y) ** 2).mean()); clim = float(((y.mean() - y) ** 2).mean())
    return {"n": len(y), "n_wet": int(y.sum()), "hit": h, "miss": m, "false": fa,
            "pod": round(h / max(h + m, 1), 3), "far": round(fa / max(h + fa, 1), 3),
            "csi": round(h / max(h + m + fa, 1), 3), "bss": round(1 - bs / clim, 3) if clim > 0 else None}


NORTH = {s for s, (_, la, _) in SYNOP_STATIONS.items() if s.startswith("175")}
groups = {"tümü": rows, "kuzey (KKTC)": [x for x in rows if x["sid"] in NORTH],
          "güney": [x for x in rows if x["sid"] not in NORTH], "Girne 17510": [x for x in rows if x["sid"] == "17510"]}
out = {"n_rows": len(rows), "groups": {}, "per_station": {}, "girne_rows": groups["Girne 17510"]}
print("\n| Grup | Model | n (ıslak) | isabet/kaçan/yanlış alarm | POD | FAR | CSI | BSS |\n|---|---|---|---|---|---|---|---|")
for g, sel in groups.items():
    out["groups"][g] = {}
    for key, thr, lab in [("radar", 0.5, "radar analizi (gözlem anı)"), ("p_blend", 0.5, "tahmin P≥0.5 (karma)"),
                          ("p_blend", 0.2, "tahmin P≥0.2 (karma)"), ("p_steps", 0.5, "tahmin P≥0.5 (saf STEPS)"),
                          ("pers2", 0.5, "persistans 2 km"), ("pers10", 0.5, "persistans 10 km")]:
        if not sel:
            continue
        sc = scores(sel, key, thr)
        out["groups"][g][lab] = sc
        print(f"| {g} | {lab} | {sc['n']} ({sc['n_wet']}) | {sc['hit']}/{sc['miss']}/{sc['false']} | {sc['pod']} | {sc['far']} | {sc['csi']} | {sc['bss']} |")
for s in sorted({x["sid"] for x in rows}):
    sel = [x for x in rows if x["sid"] == s]
    out["per_station"][s] = {"ad": SYNOP_STATIONS[s][0], "radar": scores(sel, "radar"), "tahmin": scores(sel, "p_blend")}
print("\nİstasyon bazında (radar analizi | tahmin P≥0.5): isabet/kaçan/yanlış")
for s, v in out["per_station"].items():
    a, b = v["radar"], v["tahmin"]
    print(f"  {s} {v['ad']:12s} ıslak {a['n_wet']:2d}/{a['n']:2d}  radar {a['hit']}/{a['miss']}/{a['false']}  tahmin {b['hit']}/{b['miss']}/{b['false']}")
print("\nGirne ıslak saatleri:", [(x["t"][5:16], x["radar"], round(x["p_blend"], 2)) for x in groups["Girne 17510"] if x["y"]])
print("Girne radar-ıslak / istasyon-kuru:", [(x["t"][5:16], round(x["p_blend"], 2)) for x in groups["Girne 17510"] if x["radar"] and not x["y"]])
(R_ / "exp014.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
