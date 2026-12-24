"""EXP-008: nokta olay çıkarımı parametreleri (komşuluk R0/RK, olasılık eşiği).

Her vaka: STEPS ensemble (2 km, 20 üye) bir kez üretilir. t0'da kuru + gözlenmiş,
en yakın yağışa < 60 km olan rastgele noktalarda (vaka başına ≤300):
  gözlenen başlangıç  = ilk öncü adımı k (3x3 px ortalama ≥ 0.1 mm/h)
  tahmini başlangıç  = P(k) ≥ p_thr olan ilk adım (P: üye × disk(r(τ)))
Metrikler: olay POD, FAR, CSI; isabetlerde |Δt| (dk); 'aralık kapsaması'
(gözlenen başlangıç ∈ [P≥p_lo ilk, P≥p_hi ilk] ±1 adım).
Kullanım: uv run python ../experiments/exp008_point_events.py [max_cases]
"""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, uniform_filter

from cynowcast.composite.series import frames
from cynowcast.eval.backtest import make_cases
from cynowcast.nowcast.methods import DT_S, forecast
from cynowcast.point.events import sample_point

STEP_MIN = DT_S / 60
Path("../experiments/results").mkdir(parents=True, exist_ok=True)
max_cases = int(sys.argv[1]) if len(sys.argv) > 1 else 40
rng = np.random.default_rng(0)

F = frames()
cases = make_cases(F, min_wet=0.003, max_cases=max_cases)
del F
print("cases", len(cases), flush=True)

R0S, RKS = (1.0, 2.0, 4.0), (0.0, 0.1, 0.2, 0.4)
PTHR = (0.2, 0.3, 0.4, 0.5, 0.6)
acc = {}  # (r0, rk, pthr) → sayaçlar
S = {k: [] for k in ("p_ext", "p_ref", "p_px", "mean_ref", "lead", "now_wet", "dist", "y", "case")}  # EXP-007 örnekleri
t_all = time.time()
for ci, c in enumerate(cases):
    fc = forecast("steps", c.hist, list(range(1, 7)), n_ens=20, scale=2)
    ens = fc.ens  # (M, L, ny, nx)
    ext = forecast("extrap", c.hist, list(range(1, 7)), scale=2).det  # deterministik taban
    L = ens.shape[1]
    now = c.hist[-1]
    obs_now = ~np.isnan(now)
    wet_now = np.nan_to_num(now) >= 0.1
    truth = uniform_filter(np.nan_to_num(c.truth), size=(1, 3, 3)) >= 0.1
    tvalid = (~np.isnan(c.truth)).all(axis=0) & (fc.obs > 0.5).all(axis=0)
    dist = distance_transform_edt(~wet_now)
    cand = np.argwhere(obs_now & ~wet_now & tvalid & (dist < 60) & (dist > 2))
    if len(cand) == 0:
        continue
    pts = cand[rng.choice(len(cand), size=min(300, len(cand)), replace=False)]
    # EXP-007: yağışlı + kuru tüm gözlenen noktalar (kalibrasyon örneklemi)
    ca = np.argwhere(obs_now & tvalid & (dist < 60))
    for (i, j) in ca[rng.choice(len(ca), size=min(300, len(ca)), replace=False)]:
        for k in range(L):
            v = sample_point(ens[:, k], i, j, 2.0 + 0.2 * (k + 1) * STEP_MIN)
            S["p_ext"].append((sample_point(ext[k], i, j, 2.0 + 0.2 * (k + 1) * STEP_MIN) >= 0.1).mean())
            S["p_ref"].append((v >= 0.1).mean()); S["p_px"].append((ens[:, k, i, j] >= 0.1).mean())
            S["mean_ref"].append(v.mean()); S["lead"].append(k + 1); S["now_wet"].append(wet_now[i, j])
            S["dist"].append(dist[i, j]); S["y"].append(truth[k, i, j]); S["case"].append(ci)
    for (r0, rk) in itertools.product(R0S, RKS):
        P = np.zeros((len(pts), L))
        for k in range(L):
            rad = r0 + rk * (k + 1) * STEP_MIN
            for n, (i, j) in enumerate(pts):
                v = sample_point(ens[:, k], i, j, rad)
                P[n, k] = (v >= 0.1).mean()
        o_on = np.array([np.argmax(truth[:, i, j]) if truth[:, i, j].any() else -1 for i, j in pts])
        for pt in PTHR:
            f_on = np.where((P >= pt).any(axis=1), np.argmax(P >= pt, axis=1), -1)
            lo = np.where((P >= max(pt - 0.2, 0.05)).any(axis=1), np.argmax(P >= max(pt - 0.2, 0.05), axis=1), -1)
            hi = np.where((P >= min(pt + 0.2, 0.95)).any(axis=1), np.argmax(P >= min(pt + 0.2, 0.95), axis=1), L)
            key = (r0, rk, pt)
            a = acc.setdefault(key, dict(hit=0, miss=0, fa=0, cn=0, dt=0.0, cover=0))
            hit = (o_on >= 0) & (f_on >= 0)
            a["hit"] += int(hit.sum())
            a["miss"] += int(((o_on >= 0) & (f_on < 0)).sum())
            a["fa"] += int(((o_on < 0) & (f_on >= 0)).sum())
            a["cn"] += int(((o_on < 0) & (f_on < 0)).sum())
            a["dt"] += float(np.abs(f_on[hit] - o_on[hit]).sum() * STEP_MIN)
            lo_ = np.where(lo < 0, f_on, lo)
            a["cover"] += int(((o_on >= lo_ - 1) & (o_on <= hi + 1) & hit).sum())
    print(f"case {ci + 1}/{len(cases)} {c.t0:%m-%d %H:%M} pts {len(pts)} {time.time() - t_all:.0f}s", flush=True)

np.savez_compressed("../experiments/results/exp007_samples.npz", **{k: np.array(v) for k, v in S.items()},
                    case_t0=np.array([str(c.t0) for c in cases]))
rows = []
for (r0, rk, pt), a in acc.items():
    h, m, f = a["hit"], a["miss"], a["fa"]
    rows.append({"r0_km": r0, "rk_km_per_min": rk, "p_thr": pt, "pod": round(h / max(h + m, 1), 3),
                 "far": round(f / max(h + f, 1), 3), "csi": round(h / max(h + m + f, 1), 3),
                 "mae_min": round(a["dt"] / max(h, 1), 1), "interval_cover": round(a["cover"] / max(h, 1), 3),
                 "n_onsets": h + m})
rows.sort(key=lambda r: -r["csi"])
Path("../experiments/results/exp008.json").write_text(json.dumps({"n_cases": len(cases), "rows": rows}, indent=1))
print("| R0 km | RK km/dk | P eşiği | POD | FAR | CSI | |Δt| dk | aralık kapsaması | n başlangıç |")
print("|---|---|---|---|---|---|---|---|---|")
for r in rows[:15]:
    print(f"| {r['r0_km']} | {r['rk_km_per_min']} | {r['p_thr']} | {r['pod']} | {r['far']} | {r['csi']} | {r['mae_min']} | {r['interval_cover']} | {r['n_onsets']} |")
