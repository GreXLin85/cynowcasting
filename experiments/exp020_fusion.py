"""EXP-020 (3/3): iki radarın da gördüğü ölçerlerde birleştirme. Kurallar önceden sabit: LCA eşiği 7, PFO eşiği 7/12/16
(16 ≈ 7 + 9,3: eşitlenmiş). Zaman bölmesi exp020_score ile aynı; seçim ilk yarıda, karar ikinci yarıda."""
import contextlib, io, json, runpy
from pathlib import Path

import numpy as np

H = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(H / "exp020_score.py"))
T, S, zmax, valid, G, ids, lat, d = (g[k] for k in ("T", "S", "zmax", "valid", "G", "ids", "lat", "d"))
cut = g["cut"]; zc = g["zc"]; R = []
for s, v in G.items():
    if s not in ids: continue
    n = ids.index(s)
    for t, a in v.items():
        w = np.flatnonzero((T > t - 3600) & (T <= t)); w = w[valid[w, 0, n] & valid[w, 1, n]] if len(w) else w
        if len(w) >= 5: R.append((t, n, a, w))
tt, nn, gg = (np.array([r[i] for r in R]) for i in range(3)); wet, dry = gg >= .2, gg == 0; A, B = tt <= cut, tt > cut; north = lat[nn] > 35.25
HT = d["H"]; gi = ids.index("pws:girne"); print("Girne'de ışın yüksekliği (m) LCA, PFO:", np.nanmedian(HT[:, :, gi], 0).round())
print("istasyon-saat", len(R), "ıslak", wet.sum(), "kuzey ıslak", (wet & north).sum())
any2 = lambda f: np.array([f(zmax[r[3], 0, r[1]], zmax[r[3], 1, r[1]]).sum() >= 2 for r in R])
M = {"LCA≥7 (bugünkü)": any2(lambda l, p: l >= 7), "LCA≥5": any2(lambda l, p: l >= 5)}
for q in (7, 12, 16, 20):
    M[f"PFO≥{q}"] = any2(lambda l, p: p >= q); M[f"LCA≥7 veya PFO≥{q}"] = any2(lambda l, p: (l >= 7) | (p >= q))
for q in (-2, 1, 4):
    M[f"LCA≥7 veya (LCA≥{q} ve PFO≥12)"] = any2(lambda l, p: (l >= 7) | ((l >= q) & (p >= 12)))


def c(h, m): return np.array([(h & wet & m).sum(), (~h & wet & m).sum(), (h & dry & m).sum()])
csi = lambda x: x[0] / max(x.sum(), 1); f = lambda x: f"POD {x[0]/max(x[0]+x[1],1):.2f} FAR {x[2]/max(x[0]+x[2],1):.2f} CSI {csi(x):.3f}"
rs = np.random.default_rng(0); bl = (tt // 21600).astype(int); ref = M["LCA≥7 (bugünkü)"]; out = {}
for nm, b in (("hepsi", A | B), ("kuzey", north)):
    print("\n" + nm); u = np.unique(bl[b & B]); cr = np.array([c(ref, b & B & (bl == x)) for x in u])
    for k, h in M.items():
        ch = np.array([c(h, b & B & (bl == x)) for x in u]); df = [csi(ch[i].sum(0)) - csi(cr[i].sum(0)) for i in (rs.integers(0, len(u), len(u)) for _ in range(2000))]
        e = dict(secim=csi(c(h, b & A)), sinama=csi(c(h, b & B)), d=csi(c(h, b & B)) - csi(c(ref, b & B)), ga=np.percentile(df, [5, 95]).round(3).tolist()); out[f"{nm}|{k}"] = e
        print(f"   {k:34s} seçim {f(c(h, b & A))} | sınama {f(c(h, b & B))} | ΔCSI {e['d']:+.3f} {e['ga']}")

rate = lambda z, o, th: np.where(z < th, 0, (10 ** ((z + o) / 10) / 200) ** .625)
L0 = np.array([rate(zc[r[3], 0, r[1]], 0, 7).mean() for r in R]); P0 = np.array([rate(zc[r[3], 1, r[1]], 0, 7).mean() for r in R])
w = gg >= .5; off = lambda x, m: float(np.median(16 * np.log10(gg[m & w & (x > 0)] / x[m & w & (x > 0)])))
oL, oP = off(L0, A), off(P0, A); Lr, Pr = L0 * 10 ** (oL / 16), P0 * 10 ** (oP / 16)
print(f"\nŞiddet; seçim yarısında ofsetler LCA {oL:.1f}, PFO {oP:.1f} dB; sınama yarısında LCA {off(L0,B):.1f}, PFO {off(P0,B):.1f}")
E = {"LCA tek, 14,1 dB (bugünkü)": L0 * 10 ** (14.1 / 16), "LCA kendi ofseti": Lr, "PFO kendi ofseti": Pr, "ortalama": (Lr + Pr) / 2, "büyük olan": np.maximum(Lr, Pr)}
for sp, m in (("seçim", A), ("sınama", B), ("sınama kuzey", B & north)):
    k = m & (gg >= .2); ba = [np.abs(E["LCA tek, 14,1 dB (bugünkü)"] - gg)]
    print(sp, "n", k.sum())
    for e, x in E.items():
        if k.sum() > 5: out[f"siddet|{sp}|{e}"] = [float(np.abs(x - gg)[k].mean()), float(np.corrcoef(x[m], gg[m])[0, 1]), float(x[k].sum() / gg[k].sum())]; print(f"   {e:30s} MAE {out[f'siddet|{sp}|{e}'][0]:.2f}  kor {out[f'siddet|{sp}|{e}'][1]:.2f}  toplam oran {out[f'siddet|{sp}|{e}'][2]:.2f}")
(H / "results/exp020_fusion.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
