"""EXP-020 (2/2): radar başına ofset ve yağış eşiği.
 (1) LCA−PFO farkı: simetrik seçim (ortalama > eşik), güne ve LCA uzaklığına göre.
 (2) Algılama: LCA'nın seçildiği noktalarda (bugünkü 'priority' kuralı) LCA ham eşiği taranır; saatlik ölçer olayına karşı POD/FAR/CSI.
 (3) Şiddet: radar başına medyan ofset (10·b·log10 G/R).
 Zaman bölmesi: ilk yarı (ıslak saat sayısına göre) seçim, ikinci yarı sınama. Belirsizlik: 6 saatlik blok bootstrap.
"""
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR

R0 = Path(__file__).resolve().parent / "results"
d = np.load(R0 / "exp020_points.npz"); ids = list(d["ids"]); T = d["t"]; S = d["S"].astype(np.float32); lat = d["latlon"][:, 0]; pr = d["pair"]
out = {}
day = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%m-%d")

# (1)
m = (pr[:, 0] + pr[:, 1]) / 2 > 14
m &= (pr[:, 0] > -5) & (pr[:, 1] > -5)
q = pr[m]; D = q[:, 0] - q[:, 1]; dd = np.array([day(T[int(i)]) for i in q[:, 5]])
fr = [np.median(D[q[:, 5] == f]) for f in np.unique(q[:, 5]) if (q[:, 5] == f).sum() >= 30]
print(f"(1) LCA−PFO: piksel {len(D)}, kare {len(fr)}, kare medyanlarının medyanı {np.median(fr):+.1f} dB, 10–90: {np.percentile(fr,[10,90]).round(1)}")
out["fark"] = dict(piksel=len(D), kare=len(fr), medyan=round(float(np.median(fr)), 2), p10_90=np.percentile(fr, [10, 90]).round(1).tolist(), gun={})
for g in np.unique(dd):
    if (dd == g).sum() >= 100:
        out["fark"]["gun"][g] = [int((dd == g).sum()), round(float(np.median(D[dd == g])), 1)]; print("   gün", g, out["fark"]["gun"][g])
for a, b in ((0, 40), (40, 60), (60, 80), (80, 120)):
    k = (q[:, 2] >= a) & (q[:, 2] < b)
    if k.sum() > 100:
        print(f"   LCA uzaklığı {a}-{b} km: n {k.sum()} medyan {np.median(D[k]):+.1f}  (PFO uzaklığı medyan {np.median(q[k,3]):.0f} km)")

# yer olayları: saatlik toplam
G = defaultdict(dict)
for p in (DATA_DIR / "netatmo").glob("*.jsonl"):
    for l in p.read_text().splitlines():
        r = json.loads(l); h = round(r["t"] / 3600)
        if r.get("h1") is not None and abs(r["t"] - h * 3600) <= 360:
            G[f"na:{r['sid']}"].setdefault(h * 3600, r["h1"])
aw = defaultdict(dict)
for l in (DATA_DIR / "aws/obs.jsonl").read_text().splitlines():
    w = json.loads(l); t = int(datetime.fromisoformat(w["end_utc"]).timestamp())
    for o in w["obs"]:
        if o.get("station_rain") is not None and o["station_rain"] >= 0:
            aw[f"aws:{o['station_name']}"][t] = o["station_rain"]
for s, v in aw.items():
    for t in v:
        if t % 3600 == 0 and all(t - 600 * i in v for i in range(6)):
            G[s][t] = sum(v[t - 600 * i] for i in range(6))

valid = np.isfinite(S).any(3)                       # kare, radar, nokta
zmax = np.where(valid, np.nanmax(np.where(np.isfinite(S), S, -99), 3), np.nan)
useL = valid[:, 0]
rows = []                                           # t, n, g, L mi, zmaxları (kare başına)
for s, g in G.items():
    if s not in ids: continue
    n = ids.index(s)
    for t, a in g.items():
        w = np.flatnonzero((T > t - 3600) & (T <= t))
        if len(w) < 5: continue
        L = useL[w, n]
        if L.mean() >= .8: rows.append((t, n, a, 0, w[L]))
        elif (~L & valid[w, 1, n]).mean() >= .8: rows.append((t, n, a, 1, w[~L & valid[w, 1, n]]))
tt = np.array([r[0] for r in rows]); nn = np.array([r[1] for r in rows]); gg = np.array([r[2] for r in rows]); rr = np.array([r[3] for r in rows])
wet, dry = gg >= 0.2, gg == 0
cut = np.median(tt[wet]); A, B = tt <= cut, tt > cut
print(f"\nistasyon-saat {len(rows)} (LCA {np.sum(rr==0)}, PFO {np.sum(rr==1)}), ıslak {wet.sum()}; bölme {datetime.fromtimestamp(cut, timezone.utc):%m-%d %H:%M}")
# kare sayısı: saat içinde ≥2 karede 2 km diskte eşik üstü
cnt = lambda thr: np.array([(zmax[r[4], r[3], r[1]] >= thr).sum() >= 2 for r in rows])
THR = [9, 7, 5, 3, 1, -1, -3, -5]; hit = {t: cnt(t) for t in THR}


def sc(h, m):
    H, M, F = (h & wet & m).sum(), (~h & wet & m).sum(), (h & dry & m).sum()
    return dict(POD=round(H / max(H + M, 1), 3), FAR=round(F / max(H + F, 1), 3), CSI=round(H / max(H + M + F, 1), 3), yanlis_kuru_saat=round(F / max((dry & m).sum(), 1), 4))


north = lat[nn] > 35.25
rs = np.random.default_rng(0); out["algilama"] = {}
for nm, base in (("LCA hepsi", rr == 0), ("LCA kuzey", (rr == 0) & north), ("PFO", rr == 1)):
    print(f"\n(2) {nm}: ıslak {(wet&base).sum()} kuru {(dry&base).sum()}"); out["algilama"][nm] = {}
    for t in THR:
        a, b = sc(hit[t], base & A), sc(hit[t], base & B); out["algilama"][nm][t] = dict(secim=a, sinama=b); print(f"   eşik {t:3d}: seçim {a}  sınama {b}")
    best = max(THR, key=lambda t: sc(hit[t], base & A)["CSI"])
    bl = (tt // 21600).astype(int); u = np.unique(bl[base & B])
    blk = lambda t: np.array([[(hit[t] & wet & k).sum(), (~hit[t] & wet & k).sum(), (hit[t] & dry & k).sum()] for k in (base & B & (bl == x) for x in u)])
    csi = lambda c: c[0] / max(c.sum(), 1)
    cb, c7 = blk(best), blk(7)
    df = [csi(cb[i].sum(0)) - csi(c7[i].sum(0)) for i in (rs.integers(0, len(u), len(u)) for _ in range(2000))]
    r = dict(secilen=best, dCSI_sinama=round(sc(hit[best], base & B)["CSI"] - sc(hit[7], base & B)["CSI"], 3), ga90=np.percentile(df, [5, 95]).round(3).tolist()); out["algilama"][nm]["karar"] = r; print("   →", r)

# (3)
zc = 10 * np.log10(np.nanmean(10 ** (S / 10), 3))
def hourR(r, off, thr):
    z = zc[r[4], r[3], r[1]]
    return np.where(z < thr, 0, (10 ** ((z + off) / 10) / 200) ** .625).mean()



print(); out["siddet"] = {}
for nm, base in (("LCA", rr == 0), ("LCA kuzey", (rr == 0) & north), ("LCA güney", (rr == 0) & ~north), ("PFO", rr == 1)):
    res = {}
    for sp, mm in (("hepsi", A | B), ("seçim", A), ("sınama", B)):
        k = np.flatnonzero(base & mm & (gg >= 0.5)); r0 = np.array([hourR(rows[i], 0, 3 if nm != "PFO" else 7) for i in k]); ok = r0 > 0
        res[sp] = [int(ok.sum()), round(float(np.median(16 * np.log10(gg[k][ok] / r0[ok]))), 1) if ok.sum() > 8 else None]
    out["siddet"][nm] = res; print("(3) ofset dB", nm, res)
(R0 / "exp020.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
