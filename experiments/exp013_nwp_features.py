"""EXP-013: NWP (Open-Meteo Historical Forecast: ICON-EU, ECMWF IFS 0.25°, GFS) karmaya öznitelik olarak.

Not: Historical Forecast API her saat için en yeni koşuyu birleştirir. Gerçekte ürün anında o koşu
henüz yayımlanmamış olabilir (yayın gecikmesi 2–5 sa) → bu test NWP katkısı için İYİMSER üst sınırdır.
Öznitelikler (geçerli saat = t0 + öncü):
  nwp_wet  : 3 modelden, noktaya en yakın 3×3 düğümde (~±25 km) saatlik yağış ≥ 0.1 mm olanların oranı
  nwp_logp : log(modellerin noktadaki ortalama yağışı + 0.01)
  cape     : log1p(model ortalaması CAPE, J/kg);  fzl: donma seviyesi (km)
Kullanım (engine/ içinden): uv run python ../experiments/exp013_nwp_features.py
"""
import json
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID

R = Path(__file__).resolve().parent / "results"
CACHE = R / "exp013_nwp.npz"
MODELS = ["icon_eu", "ecmwf_ifs025", "gfs_seamless"]
VARS = ["precipitation", "cape", "freezing_level_height"]
LATS = np.arange(32.5, 37.51, 0.25)
LONS = np.arange(30.25, 36.26, 0.25)

if not CACHE.exists():
    pts = [(la, lo) for la in LATS for lo in LONS]
    arr = None
    for b in range(0, len(pts), 100):
        chunk = pts[b:b + 100]
        url = ("https://historical-forecast-api.open-meteo.com/v1/forecast?"
               f"latitude={','.join(f'{p[0]:.2f}' for p in chunk)}&longitude={','.join(f'{p[1]:.2f}' for p in chunk)}"
               f"&start_date=2026-12-09&end_date=2026-12-12&hourly={','.join(VARS)}&models={','.join(MODELS)}&timezone=GMT")
        for attempt in range(5):
            try:
                with urllib.request.urlopen(url, timeout=120) as r:
                    js = json.loads(r.read())
                break
            except Exception as e:  # noqa: BLE001
                print("tekrar", e); time.sleep(10 * (attempt + 1))
        js = js if isinstance(js, list) else [js]
        if arr is None:
            times = js[0]["hourly"]["time"]
            arr = np.full((len(MODELS), len(VARS), len(times), len(pts)), np.nan, np.float32)
        for n, loc in enumerate(js):
            for mi, m in enumerate(MODELS):
                for vi, v in enumerate(VARS):
                    arr[mi, vi, :, b + n] = np.array(loc["hourly"][f"{v}_{m}"], dtype=float)
        print("indirildi", b + len(chunk), "/", len(pts), flush=True)
        time.sleep(1)
    np.savez_compressed(CACHE, arr=arr, times=np.array(times), lats=LATS, lons=LONS)

c = np.load(CACHE)
A = c["arr"].reshape(len(MODELS), len(VARS), len(c["times"]), len(LATS), len(LONS))
T0 = datetime.fromisoformat(str(c["times"][0])).replace(tzinfo=timezone.utc)
print("NWP", A.shape, "eksik oranı", np.isnan(A).mean(0).mean(-1).mean(-1).mean(-1).round(3))

d = dict(np.load(R / "exp010_samples.npz"))
lon, lat = GRID.lonlat
li = np.clip(np.rint((lat - LATS[0]) / 0.25).astype(int), 1, len(LATS) - 2)
lj = np.clip(np.rint((lon - LONS[0]) / 0.25).astype(int), 1, len(LONS) - 2)
n = len(d["y"]); NL = d["y"].shape[1]
F = {k: np.full((n, NL), np.nan, np.float32) for k in ("nwp_wet", "nwp_logp", "cape", "fzl")}
P = A[:, 0]
wet3 = np.zeros_like(P)
for di in (-1, 0, 1):
    for dj in (-1, 0, 1):
        wet3 = np.maximum(wet3, np.roll(np.roll(np.nan_to_num(P), di, -2), dj, -1))
for ci, t0s in enumerate(d["case_t0"]):
    m = d["case"] == ci
    if not m.any():
        continue
    t0 = datetime.fromisoformat(t0s)
    gi, gj = li[d["i"][m], d["j"][m]], lj[d["i"][m], d["j"][m]]
    for k in range(NL):
        v = t0 + timedelta(minutes=9.33 * (k + 1))
        h = int(np.ceil((v - T0).total_seconds() / 3600))  # saatlik yağış: önceki saatin toplamı
        if not (0 <= h < A.shape[2]):
            continue
        F["nwp_wet"][m, k] = (wet3[:, h, gi, gj] >= 0.1).mean(0)
        F["nwp_logp"][m, k] = np.log(np.nanmean(P[:, h, gi, gj], 0) + 0.01)
        F["cape"][m, k] = np.log1p(np.nanmean(A[:, 1, h, gi, gj], 0))
        F["fzl"][m, k] = np.nanmean(A[:, 2, h, gi, gj], 0) / 1000

ns = {"__file__": str(Path(__file__).with_name("exp010_blend_fit.py"))}
exec(compile(Path(__file__).with_name("exp010_blend_fit.py").read_text().split("models = {")[0], "exp010_head", "exec"), ns)
y, DAYS, fit_logit, sig, feats, LEAD_MIN = (ns[k] for k in ("y", "DAYS", "fit_logit", "sig", "feats", "LEAD_MIN"))
keep = np.isfinite(F["nwp_wet"]).all(1) & np.isfinite(F["cape"]).all(1) & np.isfinite(F["fzl"]).all(1)
print("NWP özniteliği olan nokta", keep.sum(), "/", n)
print("NWP ıslak oranı ile gözlenen ıslaklık korelasyonu (9 dk):",
      np.corrcoef(F["nwp_wet"][keep, 0], y[keep, 0])[0, 1].round(3), "| model yağışı ≥0.1 iken gözlenen ıslak oran:",
      y[keep, 0][F["nwp_wet"][keep, 0] >= 0.67].mean().round(3), "vs", y[keep, 0][F["nwp_wet"][keep, 0] == 0].mean().round(3))
y_, day_ = y[keep], ns["day"][keep]
dry = (~d["now_wet"].astype(bool) & (d["dist"] > 2))[keep]
o_on = np.where(y_[dry].any(1), y_[dry].argmax(1), -1)


def run(extra):
    Pp = np.zeros_like(y_)
    for dd in DAYS:
        te, tr = day_ == dd, day_ != dd
        for k in range(NL):
            X = feats(k, "rn2c")[keep]
            if extra:
                X = np.c_[X, np.stack([F[e][keep, k] for e in extra], 1)]
            w = fit_logit(X[tr], y_[tr, k])
            Pp[te, k] = sig(np.c_[np.ones(te.sum()), X[te]] @ w)
    bs = ((Pp - y_) ** 2).mean(0); clim = ((y_.mean(0) - y_) ** 2).mean(0)
    f = np.where((Pp[dry] >= 0.5).any(1), (Pp[dry] >= 0.5).argmax(1), -1)
    h = ((o_on >= 0) & (f >= 0)).sum(); mi = ((o_on >= 0) & (f < 0)).sum(); fa = ((o_on < 0) & (f >= 0)).sum()
    f2 = np.where((Pp[dry] >= 0.2).any(1), (Pp[dry] >= 0.2).argmax(1), -1)
    h2 = ((o_on >= 0) & (f2 >= 0)).sum(); mi2 = ((o_on >= 0) & (f2 < 0)).sum(); fa2 = ((o_on < 0) & (f2 >= 0)).sum()
    return {"bss": (1 - bs / clim).round(4).tolist(),
            "onset_p0.5": {"pod": round(h / max(h + mi, 1), 3), "far": round(fa / max(h + fa, 1), 3), "csi": round(h / max(h + mi + fa, 1), 3)},
            "onset_p0.2": {"pod": round(h2 / max(h2 + mi2, 1), 3), "far": round(fa2 / max(h2 + fa2, 1), 3), "csi": round(h2 / max(h2 + mi2 + fa2, 1), 3)}}


out = {"n_points": int(keep.sum()), "lead_min": LEAD_MIN, "models_nwp": MODELS, "optimistic_upper_bound": True, "models": {}}
print("| Model | BSS " + " / ".join(map(str, LEAD_MIN)) + " | başlıyor P≥0.5 POD/FAR/CSI | olabilir P≥0.2 POD/FAR/CSI |")
for name, extra in [("karma (EXP-010)", []), ("+ model yağışı", ["nwp_wet", "nwp_logp"]), ("+ CAPE", ["cape"]),
                    ("+ donma seviyesi", ["fzl"]), ("+ hepsi", ["nwp_wet", "nwp_logp", "cape", "fzl"])]:
    r = out["models"][name] = run(extra)
    a, b = r["onset_p0.5"], r["onset_p0.2"]
    print(f"| {name} | {' / '.join(f'{x:.3f}' for x in r['bss'])} | {a['pod']}/{a['far']}/{a['csi']} | {b['pod']}/{b['far']}/{b['csi']} |", flush=True)
(R / "exp013.json").write_text(json.dumps(out, indent=1))
