"""EXP-003b (eşleştirilmiş): LCA-only vs LCA-öncelikli vs lowest kompozit — AYNI pikseller, AYNI gerçek.

Puanlanan piksel: Girne ≤ 100 km ∩ LCA'nın gördüğü (statik) ∩ her iki tahminin taşınmış gözlem
maskesi > 0.5. Gerçek = LCA-only kompozit (bu maskede LCA-öncelikli ile aynı). 10 vaka (exp_main ile aynı).
Ayrıca "kapsam": LCA-only'nin geçerli saydığı piksel oranı (veri yok denen alan ne kadar büyüyor).
"""
import json
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.composite.series import Options, build_frame, pairs
from cynowcast.config import GIRNE
from cynowcast.eval.backtest import add_case, make_cases, new_acc, summarize, table
from cynowcast.nowcast.methods import forecast

P = pairs()
t0s = set(json.loads(Path("../experiments/results/exp_main.json").read_text())["_meta"]["case_t0"][::4])
pos = [k for k, (t, _, _) in enumerate(P) if str(t) in t0s]
need = sorted({j for k in pos for j in range(k - 3, k + 7) if 0 <= j < len(P)})
loc = [need.index(k) for k in pos]
V = {"LCA-only": Options(radars=("LCA",)), "LCA-priority": Options(method="priority"), "lowest": Options(),
     "LCA-pri2.5km": Options(method="lcapri")}
C = {n: make_cases([build_frame(*P[j], o) for j in need], idx=loc) for n, o in V.items()}
gi, gj = GRID.index(*GIRNE)
yy, xx = np.mgrid[:GRID.n, :GRID.n]
region = ((yy - gi) ** 2 + (xx - gj) ** 2 <= 100 ** 2) & ~np.isnan(C["LCA-only"][0].hist[-1])
leads = list(range(1, 7))
acc = {n: new_acc(6) for n in ["LCA-only|pri", "LCA-priority", "LCA-only|low", "lowest", "LCA-only|lp", "LCA-pri2.5km"]}
cover = []
for k in range(len(loc)):
    f = {n: forecast("extrap", C[n][k].hist, leads, scale=2) for n in V}
    truth_case = C["LCA-only"][k]
    for a, b, ka, kb in (("LCA-only", "LCA-priority", "LCA-only|pri", "LCA-priority"),
                         ("LCA-only", "lowest", "LCA-only|low", "lowest"),
                         ("LCA-only", "LCA-pri2.5km", "LCA-only|lp", "LCA-pri2.5km")):
        obs = np.minimum(f[a].obs, f[b].obs) * region[None]
        for n, key in ((a, ka), (b, kb)):
            fc = f[n]
            fc2 = type(fc)(fc.det, None, obs, fc.velocity, fc.seconds, fc.info)
            add_case(acc[key], fc2, truth_case)
    cover.append(float(((f["LCA-only"].obs > 0.5) & region[None]).mean() / max(((f["LCA-priority"].obs > 0.5) & region[None]).mean(), 1e-9)))
res = {k: summarize(v, 6) for k, v in acc.items()}
res["_cover_lca_only_vs_priority"] = round(float(np.mean(cover)), 3)
Path("../experiments/results/exp003b_paired.json").write_text(json.dumps(res, indent=1))
print(table({k: v for k, v in res.items() if not k.startswith("_")}, keys=("csi_0.1", "far_0.1", "fss1_11km")))
print("LCA-only geçerli piksel / LCA-öncelikli geçerli piksel (Girne ≤100 km):", res["_cover_lca_only_vs_priority"])
