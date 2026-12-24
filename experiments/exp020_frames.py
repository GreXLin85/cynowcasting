"""EXP-020: üç kompozit varyantı (priority / union / union3500) → data/modal/frames_e20_*.npz ve vaka listesi."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.composite.merge import composite, to_grid
from cynowcast.composite.series import pairs
from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import read_volume
from cynowcast.qc.clutter import apply_clutter_v2

V = ("priority", "union", "union3500"); M = DATA_DIR / "modal"


def one(a):
    t, l, p = a; g = []
    for f in (l, p):
        if f is not None:
            try:
                r = to_grid(read_volume(f, ("Zh",))); apply_clutter_v2(r); g.append(r)
            except Exception:
                pass
    return None if not g else np.stack([composite(g, v)[0] for v in V]).astype(np.float16)


if __name__ == "__main__":
    end = np.load("../experiments/results/exp020_points.npz")["t"].max()
    P = [x for x in pairs() if x[0].timestamp() <= end]; keep = np.ones(len(P), bool); frac = np.zeros((3, len(P)))
    mm = {v: np.lib.format.open_memmap(M / f"_e20_{v}.npy", "w+", np.float16, (len(P), GRID.n, GRID.n)) for v in V}
    with ProcessPoolExecutor(2) as ex:
        for s in range(0, len(P), 20):
            for k, z in enumerate(ex.map(one, P[s:s + 20]), s):
                for q, v in enumerate(V):
                    mm[v][k] = np.nan if z is None else z[q]
                    frac[q, k] = 0 if z is None else np.mean(np.nan_to_num(z[q], nan=-99) >= 7)
    times = np.array([x[0].isoformat() for x in P]); ts = np.array([x[0].timestamp() for x in P])
    for v in V:
        mm[v].flush(); np.savez_compressed(M / f"frames_e20_{v}.npz", times=times, dbz=mm[v]); del mm[v]; (M / f"_e20_{v}.npy").unlink()
    ks = [k for k in range(3, len(P)) if frac[1, k] > 0.002 and np.diff(ts[k - 3:k + 1]).max() <= 900]
    d = np.load("../experiments/results/exp020_points.npz"); ids = list(d["ids"]); ij = np.array([GRID.index(*x) for x in d["latlon"]])
    np.savez(M / "exp020_cases.npz", ids=np.array(ids), ij=ij, ks=np.array(ks), times=times, frac=frac)
    print("kare", len(P), "yağışlı vaka", len(ks), "yankı oranı ort.", frac.mean(1).round(4))
