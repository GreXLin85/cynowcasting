"""EXP-005 (hareket) + EXP-006 (nowcast yöntemleri) — arşiv üzerinde backtest."""
import sys, json, time
from pathlib import Path
import numpy as np
from cynowcast.composite.series import frames
from cynowcast.eval.backtest import make_cases, run, table, save
tag = sys.argv[1] if len(sys.argv) > 1 else "run"
F = frames()
cases = make_cases(F)
print("frames", len(F), "cases", len(cases), F[0].time, "→", F[-1].time, flush=True)
res = {}
# EXP-005: hareket yöntemi (extrap ile)
for mo in ["LK", "VET", "DARTS", "proesmans"]:
    t = time.time(); res[f"extrap/{mo}"] = run(cases, "extrap", motion=mo); print(mo, "%.0fs" % (time.time()-t), flush=True)
# EXP-006: yöntemler (LK hareketi)
for me in ["persistence", "sprog", "anvil", "steps"] + (["linda"] if "--linda" in sys.argv else []):
    t = time.time(); res[f"{me}/LK"] = run(cases, me, motion="LK"); print(me, "%.0fs" % (time.time()-t), flush=True)
save(res, Path(f"../experiments/results/exp005_006_{tag}.json"))
print(table(res))
print(table(res, keys=("csi_0.1", "csi_5.0", "fss1_21km")))
for k, r in res.items():
    if "crps_wet" in r: print(k, "CRPS", r["crps_wet"], "Brier", r.get("brier_0.1"))
