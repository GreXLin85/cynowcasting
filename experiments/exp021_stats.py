"""EXP-021 (1/3): parazit imzasının arşiv istatistiği.
 gate testi : D = Zh − UZh (filtreli − filtresiz). Gerçek yankıda ≤ ~0 olmalı; büyük pozitif = komşu ışından sızmış değer.
 ışın testi : F = ışındaki (r>20 km) kapıların, gürültü profilinin (20·log10 r + c) ≥ 20 dB üstünde UZh taşıyan oranı.
Kullanım (engine/): uv run python ../experiments/exp021_stats.py [süreç]"""
import sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from cynowcast.composite.series import list_volumes
from cynowcast.ingest.gamic import read_volume

OUT = Path(__file__).resolve().parent / "results" / "exp021_stats.npz"
DE = np.arange(-60, 61, 1.0)
NOISE = -45.0  # dB; UZh − 20·log10(r_km) medyanı, yankısız uzak kapılar (PFO −45, LCA −50)


def one(a):
    r, t, p = a
    try:
        v = read_volume(p, ("Zh", "UZh"))
    except Exception:
        return None
    hist = np.zeros(len(DE) - 1, np.int64); rows = []
    for k, s in enumerate(v.sweeps):
        if "UZh" not in s.moments:
            return r, t, None, None
        z, u = np.nan_to_num(s.moments["Zh"], nan=-99), np.nan_to_num(s.moments["UZh"], nan=-99); n = z.shape[1]
        rk = (np.arange(n) + .5) * s.range_step / 1000; x = u - 20 * np.log10(rk) - NOISE; far = rk > 50
        w = z >= 7; d = np.where(w, z - u, -99); hist += np.histogram(np.minimum(d[w], 59.5), DE)[0]
        y = x[:, far]; nb = np.maximum(np.roll(y, 2, 0), np.roll(y, -2, 0)); up = y > 20
        iqr = np.array([np.subtract(*np.percentile(a[b], [75, 25])) if b.sum() > 30 else 99 for a, b in zip(y, up)])
        rows.append(np.c_[np.full(len(z), k), s.azimuth, up.mean(1), (y > 45).mean(1), (up & (y - nb > 15)).mean(1), iqr, (w & far).mean(1),
                          (w & (d > 10) & (d <= 30)).sum(1), (w & (d > 30)).sum(1), (z >= 50).sum(1)])
    return r, t, hist, np.concatenate(rows).astype(np.float32)


if __name__ == "__main__":
    J = [(r, t.timestamp(), p) for r, it in list_volumes().items() for t, p in it]; t0 = time.time(); H = {"LCA": 0, "PFO": 0}; R = []; miss = 0
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        for o in ex.map(one, J, chunksize=4):
            if o is None or o[2] is None:
                miss += 1; continue
            H[o[0]] = H[o[0]] + o[2]; R.append(np.c_[np.full(len(o[3]), o[0] == "PFO"), np.full(len(o[3]), len(R)), o[3]].astype(np.float32)); R[-1] = (o[1], R[-1])
    np.savez_compressed(OUT, t=np.array([x[0] for x in R]), rays=np.concatenate([x[1] for x in R]), hL=H["LCA"], hP=H["PFO"], edges=DE)
    print("hacim", len(R), "eksik", miss, "süre", round(time.time() - t0))
