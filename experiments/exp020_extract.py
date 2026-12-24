"""EXP-020 (1/2): ölçer noktalarında iki radarın ayrı ayrı (clutter v2 + PBB düzeltmeli, en alçak kullanılabilir ışın)
yansıtıcılığı, 2 km diskteki 13 piksel; LCA–PFO ortak piksel örnekleri; kare başına yankı alanı histogramı.
Kullanım (engine/): uv run python ../experiments/exp020_extract.py [süreç]"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.composite.merge import lowest_usable, to_grid
from cynowcast.composite.series import pairs
from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import read_volume
from cynowcast.point.events import _disk
from cynowcast.qc.clutter import apply_clutter_v2
from cynowcast.qc.geometry import radar_lookup
from cynowcast.verify.ground import SYNOP_STATIONS, aws_sites

OUT = Path(__file__).resolve().parent / "results" / "exp020_points.npz"
sites = {f"synop:{k}": (v[1], v[2]) for k, v in SYNOP_STATIONS.items()} | {"pws:girne": (35.338, 33.329)}
for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
    for l in p.read_text().splitlines():
        r = json.loads(l); sites[f"na:{r['sid']}"] = (r["lat"], r["lon"])
sites.update({k: (v[1], v[2]) for k, v in aws_sites().items()})
ids = sorted(s for s, (a, b) in sites.items() if all(3 <= x < GRID.n - 3 for x in GRID.index(a, b)))
IJ = np.array([GRID.index(*sites[s]) for s in ids])
dy, dx = np.nonzero(_disk(2)); dy, dx = dy - 2, dx - 2
I, J = IJ[:, :1] + dy, IJ[:, 1:] + dx
EDGES = np.arange(-10, 61, 1.0)
DIST = None


def one(a):
    n, (t, l, p) = a
    S = np.full((2, len(ids), len(dy)), np.nan, np.float16); H = np.full((2, len(ids)), np.nan, np.float32); hist = np.zeros((2, len(EDGES) - 1), np.int32); pair = np.zeros((0, 6), np.float32)
    g = {}
    for r, f in enumerate((l, p)):
        if f is None:
            continue
        try:
            rg = to_grid(read_volume(f, ("Zh",))); apply_clutter_v2(rg)
        except Exception:
            continue
        z, h, _ = lowest_usable(rg)
        S[r] = z[I, J]; H[r] = h[IJ[:, 0], IJ[:, 1]]; hist[r] = np.histogram(z[np.isfinite(z)], EDGES)[0]; g[r] = rg
    if len(g) == 2:
        rs = np.random.default_rng(n); dl, dp = radar_lookup("LCA")["dist"] / 1000, radar_lookup("PFO")["dist"] / 1000; out = []
        for i in range(3):
            for j in range(3):
                A, B = g[0], g[1]
                ok = (np.abs(A.h[i] - B.h[j]) < 250) & (np.maximum(A.h[i], B.h[j]) < 2500) & (A.cbb[i] < .05) & (B.cbb[j] < .05) & np.isfinite(A.dbz[i]) & np.isfinite(B.dbz[j]) & ((A.dbz[i] > 8) | (B.dbz[j] > 15))
                if ok.any():
                    out.append(np.c_[A.dbz[i][ok], B.dbz[j][ok], dl[ok], dp[ok], A.h[i][ok], np.full(ok.sum(), n)])
        if out:
            pair = np.concatenate(out).astype(np.float32)
            if len(pair) > 1500:
                pair = pair[rs.choice(len(pair), 1500, replace=False)]
    return S, H, hist, pair


if __name__ == "__main__":
    P = pairs(); t0 = time.time()
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
        R = list(ex.map(one, enumerate(P), chunksize=6))
    np.savez_compressed(OUT, ids=np.array(ids), latlon=np.array([sites[s] for s in ids]), t=np.array([x[0].timestamp() for x in P]), S=np.stack([r[0] for r in R]),
                        H=np.stack([r[1] for r in R]), hist=np.stack([r[2] for r in R]), edges=EDGES, pair=np.concatenate([r[3] for r in R]), has=np.array([[x[1] is not None, x[2] is not None] for x in P]))
    print("kare", len(P), "nokta", len(ids), "süre", round(time.time() - t0), "s")
