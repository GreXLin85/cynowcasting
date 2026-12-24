"""EXP-021 (3/3): filtre kapalı/açık — harita kalıntısı, saatlik ölçer algılaması, şiddet, silinen/eklenen yankının yerdeki karşılığı."""
import contextlib, io, json, runpy
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR

H = Path(__file__).resolve().parent; out = {}
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(H / "exp020_score.py"))
G = g["G"]; d = np.load(H / "results/exp021_points.npz"); ids = list(d["ids"]); lat = d["latlon"][:, 0]; T = d["t"]; S = d["S"].astype(np.float32)
lon, la = GRID.lonlat; ada = (la > 34.5) & (la < 35.75) & (lon > 32.2) & (lon < 34.7)
print("toplam [LCA,PFO]×[ışın,sızıntı,yalnız,gözlem-yok]", d["stats"].sum(0).tolist()); C = {}
for v in ("off", "rfi"):
    z = np.load(DATA_DIR / f"modal/frames_e21_{v}.npz")["dbz"]; r = np.zeros((len(z), 2, 4), int); nan = 0
    for k in range(len(z)):
        x = np.nan_to_num(z[k].astype(np.float32), nan=-99); nan += np.isnan(z[k]).sum()
        for j, m in enumerate((slice(None), ada)):
            r[k, j] = [(x[m] >= q).sum() for q in (7, 30, 40, 50)]
    C[v] = r; del z
    out[f"harita|{v}"] = dict(alan=r[:, 0].sum(0).tolist(), ada=r[:, 1].sum(0).tolist(), kare50_alan=int((r[:, 0, 3] >= 30).sum()), kare50_ada=int((r[:, 1, 3] >= 30).sum()), kare50_ada1=int((r[:, 1, 3] >= 1).sum()), nan=int(nan))
    print(v, "kare", len(r), "piksel ≥7/30/40/50", out[f"harita|{v}"])
with np.errstate(all="ignore"):
    ok = np.isfinite(S).any(3); zm = np.where(ok, np.nanmax(np.where(np.isfinite(S), S, -99), 3), np.nan); zc = 10 * np.log10(np.nanmean(10 ** (S / 10), 3))
R = []
for s, v in G.items():
    if s in ids:
        n = ids.index(s)
        for t, a in v.items():
            w = np.flatnonzero((T > t - 3600) & (T <= t)); w = w[ok[:, w, n].all(0)]
            if len(w) >= 5: R.append((t, n, a, w))
tt, nn, gg = (np.array([r[i] for r in R]) for i in range(3)); wet, dry = gg >= .2, gg == 0; cut = g["cut"]; B = tt > cut; north = lat[nn] > 35.25
hit = np.array([[(zm[i, r[3], r[1]] >= 7).sum() >= 2 for r in R] for i in (0, 1)])
rate = lambda z: np.where(z < 7, 0, (10 ** ((z + 13.74) / 10) / 200) ** .625)
rr = np.array([[rate(zc[i, r[3], r[1]]).mean() for r in R] for i in (0, 1)])
def c(h, m): return np.array([(h & wet & m).sum(), (~h & wet & m).sum(), (h & dry & m).sum()])
csi = lambda x: x[0] / max(x.sum(), 1); rs = np.random.default_rng(0); bl = (tt // 21600).astype(int)
print("\nistasyon-saat", len(R), "ıslak", wet.sum(), "kararı değişen", (hit[0] != hit[1]).sum(), "→ kapanan ıslak/kuru", (hit[0] & ~hit[1] & wet).sum(), (hit[0] & ~hit[1] & dry).sum(), "açılan ıslak/kuru", (~hit[0] & hit[1] & wet).sum(), (~hit[0] & hit[1] & dry).sum())
for nm, m in (("hepsi", B | ~B), ("ikinci yarı", B), ("kuzey", north)):
    u = np.unique(bl[m]); K = np.array([[c(hit[i], m & (bl == x)) for x in u] for i in (0, 1)]); df = [csi(K[1][q].sum(0)) - csi(K[0][q].sum(0)) for q in (rs.integers(0, len(u), len(u)) for _ in range(2000))]
    for i, v in enumerate(("off", "rfi")):
        x = c(hit[i], m); k = m & wet; e = dict(POD=x[0] / (x[0] + x[1]), FAR=x[2] / max(x[0] + x[2], 1), CSI=csi(x), MAE=np.abs(rr[i] - gg)[k].mean(), MAE2=np.abs(rr[i] - gg)[m & (gg >= 2)].mean(), kuru_yanlis_mm=rr[i][m & dry].mean(), en_buyuk=rr[i][m].max())
        if i: e["dCSI_ga"] = np.percentile(df, [5, 95]).round(4).tolist()
        out[f"olcer|{nm}|{v}"] = e; print(f"  {nm:12s} {v}", {a: (round(float(b), 4) if not isinstance(b, list) else b) for a, b in e.items()})
# silinen / eklenen yankı: o saatte ölçer ne diyor?
ch = {"silinen": (zm[0] >= 7) & ~(zm[1] >= 7), "eklenen": ~(zm[0] >= 7) & (zm[1] >= 7), "zayıflayan >10 dB": (zm[0] >= 7) & (zm[0] - zm[1] > 10)}
for nm, m in ch.items():
    w = f = 0
    for r in R:
        q = m[r[3], r[1]].sum(); w += q * (r[2] >= .2); f += q * (r[2] == 0)
    b = [(zm[0][r[3], r[1]] >= 7).sum() * np.array([r[2] >= .2, r[2] == 0]) for r in R]; b = np.sum(b, 0)
    out[f"degisim|{nm}"] = [int(w), int(f)]; print(f"  {nm}: kare-nokta ıslak saatte {w}, kuru saatte {f}  (tüm yankılar: ıslak {b[0]}, kuru {b[1]})")
gi = ids.index("pws:girne"); q = np.nan_to_num(zm[:, :, gi], nan=-99); print("Girne: fark >1 dB kare", int((np.abs(q[0] - q[1]) > 1).sum()), "/", len(T), "≥7 kare", (q >= 7).sum(1))
(H / "results/exp021.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
