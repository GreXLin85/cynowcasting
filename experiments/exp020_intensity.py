"""EXP-020: şiddet. Operasyonel taklit: her saat için ofset, önceki 72 saatin ıslak çiftlerinin medyanı (kalibrasyonla aynı kural);
bugünkü (priority) ve union3500 kompozitinin saatlik miktarı ölçerle kıyaslanır."""
import contextlib, io, runpy
from pathlib import Path
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(Path(__file__).parent / "exp020_score.py"))
T, S, G, ids, lat, d, cut = (g[k] for k in ("T", "S", "G", "ids", "lat", "d", "cut")); Hh = d["H"]
zc = 10 * np.log10(np.nanmean(10 ** (S / 10), 3)); L, P = zc[:, 0], zc[:, 1]
use = np.isfinite(P) & (Hh[:, 1] <= 3500)
C = {"priority": np.where(np.isfinite(L), L, P), "union3500": np.where(np.isfinite(L), np.where(use, np.fmax(L, P), L), P)}
rows = {c: [] for c in C}
for s, v in G.items():
    if s not in ids: continue
    n = ids.index(s)
    for t, a in v.items():
        w = (T > t - 3600) & (T <= t) & np.isfinite(C["priority"][:, n])
        if w.sum() >= 5:
            for c, z in C.items():
                x = z[w, n]; rows[c].append((t, n, a, np.where(x < 7, 0, (10 ** (x / 10) / 200) ** .625).mean()))
for c, r in rows.items():
    r = np.array(r); t, n, a, x = r.T; n = n.astype(int); off = np.full(len(t), np.nan); ok = (a >= .5) & (x > 0)
    for h in np.unique(t):
        p = ok & (t < h) & (t >= h - 72 * 3600)
        if p.sum() >= 15: off[t == h] = np.median(16 * np.log10(a[p] / x[p]))
    for lab, y in (("kayan ofset", x * 10 ** (off / 16)), ("sabit 14,1", x * 10 ** (14.1 / 16))):
     for nm, m in (("tümü", np.isfinite(off)), ("ikinci yarı", np.isfinite(off) & (t > cut)), ("kuzey", np.isfinite(off) & (lat[n] > 35.25))):
         w = m & (a >= .2); b = m & (a >= 2)
         print(f"{c:10s} {lab:12s} {nm:12s} ıslak {w.sum():4d} ofset {np.nanmedian(off[m]):5.1f}  MAE {np.abs(y-a)[w].mean():.2f}  MAE≥2 {np.abs(y-a)[b].mean() if b.any() else np.nan:.2f}  kor {np.corrcoef(a[m],y[m])[0,1]:.2f}  toplam oran {y[w].sum()/a[w].sum():.2f}")
