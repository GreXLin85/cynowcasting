"""EXP-019 (2/2): ΦDP kanalı sağlıklı mı, işareti doğru mu; KDP–Z öz-tutarlılığından kalibrasyon açığı.

(a) keep/ ham dosyalarda gerçek ZDR = Zh − Zv, SNRv.
(b) reduced/ taramalarında 5 km'lik ışın parçaları (8–45 km, ışın < 1,5 km, SNRh > 15 dB): ölçülen ΔΦDP/2 ile
    Zh'den beklenen ∫KDP. X-band: R = 15.81·KDP^0.7992 (Py-ART), Z = 200·R^1.6.
    Beklenen KDP ∝ Z^0.782 → oran = işaret · 10^(0.0782·ofset).
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from cynowcast.composite.series import list_volumes
from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import read_volume

EX = 1 / (1.6 * 0.7992)
kdp_z = lambda dbz: (np.power(10 ** (dbz / 10) / 200, 1 / 1.6) / 15.81) ** (1 / 0.7992)
SEG = 50  # kapı (100 m)


def raw(p):
    v = read_volume(p, ("Zh", "Zv", "SNRv", "SNRh"), 3); out = []
    for s in v.sweeps:
        m = s.moments; a = slice(80, 450); n = min(len(x) for x in m.values())
        zh, zv, sv = m["Zh"][:, a], m["Zv"][:, a], m["SNRv"][:, a]
        w = (zh > 15) & (m["SNRh"][:, a] > 15)
        if w.sum() > 50:
            out.append([np.median((zh - zv)[w & np.isfinite(zv)]) if (w & np.isfinite(zv)).sum() > 20 else np.nan, np.nanmedian(sv[w]), np.median(m["SNRh"][:, a][w]), w.sum(), np.isfinite(zv)[w].mean()])
    return out


def segs(p):
    try:
        v = read_volume(p, ("Zh", "PHIDP", "SNRh"), 3)
    except Exception:
        return np.zeros((0, 6), np.float32)
    out = []
    for k, s in enumerate(v.sweeps):
        z, ph, sn = (s.moments[x] for x in ("Zh", "PHIDP", "SNRh"))
        for g0 in range(80, 450 - SEG, SEG):
            r = (g0 + SEG / 2) * 100; h = v.alt + r * np.sin(np.radians(s.elevation)) + r * r / (2 * 8.5e6)
            if h > 1800:
                continue
            Z, P, S = z[:, g0:g0 + SEG], ph[:, g0:g0 + SEG], sn[:, g0:g0 + SEG]
            ok = np.isfinite(Z) & np.isfinite(P) & (S > 15) & (Z > 12)
            for i in np.flatnonzero(ok.sum(1) >= 0.8 * SEG):
                y = P[i][ok[i]]; x = np.flatnonzero(ok[i]) * 0.1
                y = (y - np.median(y) + 180) % 360 - 180
                A = np.polyfit(x, y, 1); res = np.std(y - np.polyval(A, x))
                out.append((k, r / 1000, A[0] / 2, kdp_z(Z[i][ok[i]]).mean(), res, 10 * np.log10((10 ** (Z[i][ok[i]] / 10)).mean())))
    return np.array(out, np.float32).reshape(-1, 6)


if __name__ == "__main__":
    for r in ("LCA", "PFO"):
        fs = sorted((DATA_DIR / "keep").glob(f"*{r}*.h5"))[::6]
        with ProcessPoolExecutor(3) as ex:
            X = np.array([y for x in ex.map(raw, fs) for y in x])
        print(f"{r} ham dosya {len(fs)}: Zh−Zv medyan {np.nanmedian(X[:,0]):.1f} dB (10–90: {np.nanpercentile(X[:,0],10):.1f}..{np.nanpercentile(X[:,0],90):.1f}) · SNRv {np.nanmedian(X[:,1]):.1f} SNRh {np.nanmedian(X[:,2]):.1f} dB · V kanalı dolu oranı {np.nanmedian(X[:,4]):.2f}", flush=True)
    rs = np.random.default_rng(0)
    for r in ("LCA", "PFO"):
        V = list_volumes()[r]
        with ProcessPoolExecutor(3) as ex:
            S = list(ex.map(segs, [p for _, p in V], chunksize=8))
        vid = np.concatenate([np.full(len(s), i) for i, s in enumerate(S)]); S = np.concatenate(S)
        np.savez_compressed(DATA_DIR / "cache" / f"exp019_{r}.npz", S=S, vid=vid)
        print(f"\n{r}: parça {len(S)} · ΦDP saçılımı medyan {np.median(S[:,4]):.1f}°")
        g = S[S[:, 4] < 12]; v = vid[S[:, 4] < 12]
        print("   temiz parça (saçılım < 12°):", len(g))
        for lo, hi in ((12, 18), (18, 22), (22, 26), (26, 30), (30, 34), (34, 50)):
            m = (g[:, 5] >= lo) & (g[:, 5] < hi)
            if m.sum() > 30:
                print(f"   Z {lo}-{hi}: n {m.sum():6d} KDP medyan {np.median(g[m,2]):+.3f} ort {g[m,2].mean():+.3f} · Zh'den (ofsetsiz) {g[m,3].mean():.3f} · +14 dB ile {g[m,3].mean()*10**(.0782*14):.3f} °/km")
        if len(g) > 200:
            u = np.unique(v); q = lambda vs: None
            N = np.array([g[v == a, 2].sum() for a in u]); D = np.array([g[v == a, 3].sum() for a in u])
            b = [(N[i].sum() / D[i].sum()) for i in (rs.integers(0, len(u), len(u)) for _ in range(1000))]
            rt = N.sum() / D.sum(); f = lambda x: 10 * np.log10(abs(x)) / 0.782
            print(f"   oran {rt:+.2f} (%90 {np.percentile(b,5):+.2f}..{np.percentile(b,95):+.2f}) → işaret {'TERS' if rt<0 else 'düz'}, kalibrasyon açığı {f(rt):.1f} dB (%90 {f(np.percentile(b,95 if rt<0 else 5)):.1f}..{f(np.percentile(b,5 if rt<0 else 95)):.1f})")
