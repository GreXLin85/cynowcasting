"""Ana deney seti — EXP-005 (hareket), EXP-006 (yöntem), EXP-003b (kompozit), EXP-009 (çapraz).

Bellek güvenli: aşamalar sırayla, her koşudan sonra JSON'a yazılır (yarıda kalırsa
kaldığı yerden devam eder). Kullanım (engine/ içinden):
  uv run python ../experiments/exp_main.py [aşama ...]   # aşamalar: motion methods comp cross
"""
import json
import sys
import time
from pathlib import Path

from cynowcast.composite.series import Options, build_frame, frames, pairs
import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import GIRNE
from cynowcast.eval.backtest import case_indices, make_cases, run, table

_gi, _gj = GRID.index(*GIRNE)
_yy, _xx = np.mgrid[:GRID.n, :GRID.n]
GIRNE100 = (_yy - _gi) ** 2 + (_xx - _gj) ** 2 <= 100 ** 2

OUT = Path("../experiments/results/exp_main.json")
N_CASES = 40
res = json.loads(OUT.read_text()) if OUT.exists() else {}


def go(name, cases, *a, **kw):
    if name in res:
        print("skip", name, flush=True)
        return
    t = time.time()
    res[name] = run(cases, *a, **kw)
    res[name]["wall_s"] = round(time.time() - t)
    OUT.write_text(json.dumps(res, indent=1, default=str))
    r = res[name]
    print(f"{name:32s} {r['wall_s']:5d}s csi1@28={r['csi_1.0'][2]} fss11@56={r['fss1_11km'][5]} "
          f"onset={r.get('onset_hit_rate')}", flush=True)


stages = sys.argv[1:] or ["motion", "methods", "cross", "comp"]
F = frames()
idx = case_indices(F, max_cases=N_CASES)
print(f"frames {len(F)} {F[0].time:%m-%d %H:%M}→{F[-1].time:%m-%d %H:%M}, cases {len(idx)}", flush=True)
cases = make_cases(F, idx=idx)
res["_meta"] = {"n_frames": len(F), "t_first": str(F[0].time), "t_last": str(F[-1].time),
                "case_t0": [str(c.t0) for c in cases]}
del F

if "motion" in stages:  # EXP-005
    for mo in ["LK", "DARTS", "proesmans", "VET"]:
        go(f"extrap/{mo}", cases, "extrap", motion=mo)
if "methods" in stages:  # EXP-006
    go("persistence", cases, "persistence")
    for me in ["sprog", "anvil"]:
        go(f"{me}/LK", cases, me, motion="LK")
    go("steps10/LK[10 vaka]", cases[::4], "steps", motion="LK", n_ens=10)  # 1 km STEPS ~3 GB: az vaka
    go("linda/LK[10 vaka]", cases[::4], "linda", motion="LK")
    go("extrap/LK[10 vaka]", cases[::4], "extrap", motion="LK")  # LINDA ile adil kıyas
if "cross" in stages:  # EXP-009
    go("extrap/LK@2km", cases, "extrap", motion="LK", scale=2)
    go("sprog/LK@2km", cases, "sprog", motion="LK", scale=2)
    go("steps10/LK@2km", cases, "steps", motion="LK", n_ens=10, scale=2)
    go("steps10/LK@2km[10 vaka]", cases[::4], "steps", motion="LK", n_ens=10, scale=2)  # 1 km ile adil kıyas
    go("steps20/LK@2km", cases, "steps", motion="LK", n_ens=20, scale=2)
    go("steps10/DARTS@2km", cases, "steps", motion="DARTS", n_ens=10, scale=2)
if "comp" in stages:  # EXP-003b: kompozit/QC varyantları (her biri kendi kompozitine karşı; 10 vaka)
    P = pairs()
    variants = {"lowest": Options(), "max": Options(method="max"), "quality": Options(method="quality"),
                "LCA-only": Options(radars=("LCA",)), "atten": Options(atten=True),
                "LCA-priority": Options(method="priority")}
    sub = cases[::4]
    t0s = {str(c.t0) for c in sub}
    pos = [k for k, (t, _, _) in enumerate(P) if str(t) in t0s]
    del cases, sub
    need = sorted({j for k in pos for j in range(k - 3, k + 7) if 0 <= j < len(P)})
    # ortak maske: LCA'nın gördüğü (statik) ∩ Girne ≤ 100 km → orada tüm varyantların "gerçeği" LCA'dır
    LCAOBS = ~np.isnan(build_frame(*P[need[0]], Options(radars=("LCA",))).dbz)
    COMMON = GIRNE100 & LCAOBS
    loc = [need.index(k) for k in pos]
    for name, opt in variants.items():
        if f"compL:{name}" in res:
            continue
        seq = [build_frame(*P[j], opt) for j in need]
        cs = make_cases(seq, idx=loc)
        go(f"comp:{name}", cs, "extrap", motion="LK", scale=2)
        go(f"comp100:{name}", cs, "extrap", motion="LK", scale=2, region=GIRNE100)  # Girne ≤ 100 km
        if name in ("lowest", "LCA-only", "LCA-priority", "max"):
            go(f"compL:{name}", cs, "extrap", motion="LK", scale=2, region=COMMON)
        del seq, cs

print(table({k: v for k, v in res.items() if not k.startswith("_")}))
print(table({k: v for k, v in res.items() if not k.startswith("_")}, keys=("csi_0.1", "csi_5.0", "fss1_21km")))
for k, r in res.items():
    if "crps_wet" in r:
        print(k, "CRPS", r["crps_wet"], "Brier", r.get("brier_0.1"))
