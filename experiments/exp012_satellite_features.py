"""EXP-012: MTG bulut maskesi + yıldırım, STEPS+RainNet karmasına ek öznitelik olarak.

Gerçekçi gecikme: ürün t0'dan ~12 dk sonra yayımlanıyor; o anda
  bulut maskesi (16 dk gecikme) → t0'ın 10 dk dilimi − 20 dk (lag 2),
  yıldırım (6 dk gecikme)       → t0'ın dilimi − 10 dk (lag 1).
Öznitelikler t0'da, nokta çevresinde (bulut alanı taşınmıyor):
  cloudy_r{5,15,30}: bulutlu (kod 2/3) oranı, disk r km;  li_r30: 30 km içindeki 20 dk yıldırım (log1p)
Girdi: experiments/results/exp010_samples.npz, data/eumetsat/{clm,li}
Kullanım (engine/ içinden): uv run python ../experiments/exp012_satellite_features.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve

from cynowcast.config import DATA_DIR
from cynowcast.point.events import _disk

R = Path(__file__).resolve().parent / "results"
d = dict(np.load(R / "exp010_samples.npz"))
E = DATA_DIR / "eumetsat"


def slot(t, lag):
    t = t.astimezone(timezone.utc).replace(tzinfo=None, second=0, microsecond=0)
    return t.replace(minute=t.minute - t.minute % 10) - timedelta(minutes=10 * lag)


def disk_mean(a, r):
    k = _disk(r).astype(np.float32)
    return fftconvolve(a, k, mode="same") / fftconvolve(np.ones_like(a), k, mode="same")


n = len(d["y"])
F = {k: np.full(n, np.nan, np.float32) for k in ("cloudy_r5", "cloudy_r15", "cloudy_r30", "li_r30")}
for ci, t0s in enumerate(d["case_t0"]):
    m = d["case"] == ci
    if not m.any():
        continue
    t0 = datetime.fromisoformat(t0s)
    I, J = d["i"][m], d["j"][m]
    p = E / "clm" / f"{slot(t0, 2):%Y%m%d%H%M}.npz"
    if p.exists():
        cl = np.isin(np.load(p)["cloud_state"], (2, 3)).astype(np.float32)
        for r in (5, 15, 30):
            F[f"cloudy_r{r}"][m] = disk_mean(cl, r)[I, J]
    li = np.zeros((512, 512), np.float32)
    for lag in (1, 2):
        q = E / "li" / f"{slot(t0, lag):%Y%m%d%H%M}.npz"
        if q.exists():
            li += np.load(q)["flashes"]
    F["li_r30"][m] = np.log1p(fftconvolve(li, _disk(30).astype(np.float32), mode="same")[I, J].clip(0))

ok = np.isfinite(F["cloudy_r5"])
print("uydu özniteliği olan nokta", ok.sum(), "/", n, "| yıldırımlı nokta", (F["li_r30"] > 0.1).sum())

# EXP-010 betiğindeki uydurma/CV altyapısı
src = Path(__file__).with_name("exp010_blend_fit.py").read_text().split("models = {")[0]
ns = {"__file__": str(Path(__file__).with_name("exp010_blend_fit.py"))}
exec(compile(src, "exp010_head", "exec"), ns)
for k in ("y", "NL", "LEAD_MIN", "DAYS", "fit_logit", "sig", "feats"):
    globals()[k] = ns[k]
day = ns["day"]
keep = ok
y_ = y[keep]
day_ = day[keep]
dry = (~d["now_wet"].astype(bool) & (d["dist"] > 2))[keep]
o_on = np.where(y_[dry].any(1), y_[dry].argmax(1), -1)


def run(extra):
    P = np.zeros_like(y_)
    for dd in DAYS:
        te, tr = day_ == dd, day_ != dd
        for k in range(NL):
            X = feats(k, "rn2c")[keep]
            if extra:
                X = np.c_[X, np.stack([F[e][keep] for e in extra], 1)]
            w = fit_logit(X[tr], y_[tr, k])
            P[te, k] = sig(np.c_[np.ones(te.sum()), X[te]] @ w)
    bs = ((P - y_) ** 2).mean(0)
    clim = ((y_.mean(0) - y_) ** 2).mean(0)
    f = np.where((P[dry] >= 0.5).any(1), (P[dry] >= 0.5).argmax(1), -1)
    h = ((o_on >= 0) & (f >= 0)).sum(); mi = ((o_on >= 0) & (f < 0)).sum(); fa = ((o_on < 0) & (f >= 0)).sum()
    return {"bss": (1 - bs / clim).round(4).tolist(), "onset_p0.5": {"pod": round(h / max(h + mi, 1), 3),
            "far": round(fa / max(h + fa, 1), 3), "csi": round(h / max(h + mi + fa, 1), 3)}}


out = {"n_points": int(keep.sum()), "lead_min": LEAD_MIN, "models": {}}
for name, extra in [("karma (EXP-010)", []), ("+ bulut 5 km", ["cloudy_r5"]), ("+ bulut 5/15/30 km", ["cloudy_r5", "cloudy_r15", "cloudy_r30"]),
                    ("+ yıldırım 30 km", ["li_r30"]), ("+ bulut + yıldırım", ["cloudy_r5", "cloudy_r15", "cloudy_r30", "li_r30"])]:
    out["models"][name] = run(extra)
    r = out["models"][name]
    print(f"| {name} | {' / '.join(f'{x:.3f}' for x in r['bss'])} | {r['onset_p0.5']['pod']}/{r['onset_p0.5']['far']}/{r['onset_p0.5']['csi']} |", flush=True)
(R / "exp012.json").write_text(json.dumps(out, indent=1))
