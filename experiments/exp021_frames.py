"""EXP-021 (2/3): parazit filtresi açık/kapalı union3500 kompozitleri + ölçer noktaları.
Çıktı: data/modal/frames_e21_{off,rfi}.npz, results/exp021_points.npz. Kullanım (engine/): uv run python ../experiments/exp021_frames.py"""
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.composite.merge import composite, to_grid
from cynowcast.composite.series import pairs
from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import read_volume
from cynowcast.point.events import _disk
from cynowcast.qc.clutter import apply_clutter_v2
from cynowcast.qc.interference import clean_volume

V = ("off", "rfi"); M = DATA_DIR / "modal"; R = "../experiments/results/"
d0 = np.load(R + "exp020_points.npz"); IJ = np.array([GRID.index(*x) for x in d0["latlon"]])
dy, dx = np.nonzero(_disk(2)); I, J = IJ[:, :1] + dy - 2, IJ[:, 1:] + dx - 2


def one(a):
    t, l, p = a; g = {v: [] for v in V}; st = np.zeros((2, 4), int)
    for r, f in enumerate((l, p)):
        if f is None:
            continue
        try:
            vol = read_volume(f, ("Zh", "UZh"))
        except Exception:
            continue
        x = to_grid(vol); apply_clutter_v2(x); g["off"].append(x)
        st[r] = list(clean_volume(vol).values()); x = to_grid(vol); apply_clutter_v2(x); g["rfi"].append(x)
    if not g["off"]:
        return None, st
    return np.stack([composite(g[v], "union3500")[0] for v in V]).astype(np.float16), st


if __name__ == "__main__":
    P = pairs(); t0 = time.time(); S = np.full((2, len(P), len(IJ), len(dy)), np.nan, np.float16); st = np.zeros((len(P), 2, 4), int)
    mm = {v: np.lib.format.open_memmap(M / f"_e21_{v}.npy", "w+", np.float16, (len(P), GRID.n, GRID.n)) for v in V}
    with ProcessPoolExecutor(2) as ex:
        for s in range(0, len(P), 20):
            for k, (z, q) in enumerate(ex.map(one, P[s:s + 20]), s):
                st[k] = q
                for i, v in enumerate(V):
                    mm[v][k] = np.nan if z is None else z[i]
                    S[i, k] = mm[v][k][I, J]
    times = np.array([x[0].isoformat() for x in P])
    for v in V:
        mm[v].flush(); np.savez_compressed(M / f"frames_e21_{v}.npz", times=times, dbz=mm[v]); del mm[v]; (M / f"_e21_{v}.npy").unlink()
    np.savez_compressed(R + "exp021_points.npz", ids=d0["ids"], latlon=d0["latlon"], t=np.array([x[0].timestamp() for x in P]), S=S, stats=st)
    print("kare", len(P), "süre", round(time.time() - t0), "s; toplam [LCA, PFO] × [ışın, sızıntı, yalnız, gözlem-yok]", st.sum(0).tolist())
