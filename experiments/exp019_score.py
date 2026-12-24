"""EXP-019 (3/3): PFO'nun gördüğü ölçerlerde saatlik yağış: Z tabanlı, KDP tabanlı ve karma tahminciler.
Ayrıca LCA−PFO yansıtıcılık farkı (benzer yükseklikte ortak pikseller)."""
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR

d = np.load(Path(__file__).parent / "results/exp019_points.npz"); ids = list(d["ids"]); V = list(d["vars"])
G = defaultdict(dict)
for p in (DATA_DIR / "netatmo").glob("*.jsonl"):
    for l in p.read_text().splitlines():
        q = json.loads(l); h = round(q["t"] / 3600)
        if q.get("h1") is not None and abs(q["t"] - h * 3600) <= 360:
            G[f"na:{q['sid']}"].setdefault(h * 3600, q["h1"])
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


def rz(z, off):
    return np.where(z < 7, 0, (10 ** ((z + off) / 10) / 200) ** (1 / 1.6))


X, T, geo = d["PFO_x"], d["PFO_t"], d["PFO_geo"]
z, k, pia = (X[:, V.index(n)] for n in ("z", "kfit", "pia"))
rk = 15.81 * np.clip(np.nan_to_num(k), 0, 12) ** 0.7992
E = {"Z +14,1 dB (bugünkü)": rz(z, 14.1), "Z +10,3 dB (öz-tutarlı)": rz(z, 10.3),
     "Z +10,3 + zayıflama düz.": rz(z + np.where(z >= 7, np.minimum(pia, 10), 0), 10.3),
     "KDP": rk}
for th in (0.3, 0.6):
    E[f"karma: KDP ≥ {th} ise KDP, değilse Z+10,3"] = np.where(np.nan_to_num(k) >= th, rk, rz(z, 10.3))
rows = []
for s, g in G.items():
    if s not in ids:
        continue
    n = ids.index(s)
    if not np.isfinite(geo[n, 2]) or geo[n, 4] == 1:
        continue
    for t, a in g.items():
        w = (T > t - 3600) & (T <= t) & np.isfinite(z[:, n])
        if w.sum() >= 5:
            rows.append((n, t, a, geo[n, 1] / 1000, geo[n, 2], *[e[w, n].mean() for e in E.values()]))
R = np.array(rows); print("saatlik çift", len(R), "istasyon", len(set(R[:, 0])), "G≥0.3:", (R[:, 2] >= .3).sum(), "G≥2:", (R[:, 2] >= 2).sum(), "G≥5:", (R[:, 2] >= 5).sum())
out, rs = {}, np.random.default_rng(0)
for name, m in (("hepsi", R[:, 0] >= 0), ("<60 km, ışın <2 km", (R[:, 3] < 60) & (R[:, 4] < 2000)), ("≥60 km veya ≥2 km", (R[:, 3] >= 60) | (R[:, 4] >= 2000))):
    S = R[m]; g = S[:, 2]; w = (g >= 0.3); b = g >= 2
    print(f"\n{name}: çift {m.sum()}, G≥0.3 {w.sum()}, G≥2 {b.sum()}")
    out[name] = {}
    for i, e in enumerate(E):
        r = S[:, 5 + i]; both = w & (r > 0.05)
        if both.sum() < 10:
            print("   yetersiz"); break
        lr = np.log10(r[both] / g[both])
        q = dict(toplam_oran=round(r[w].sum() / g[w].sum(), 2), medyan_oran=round(10 ** np.median(lr), 2), kor=round(np.corrcoef(g, r)[0, 1], 2),
                 mae_islak=round(np.abs(r - g)[w].mean(), 2), mae_kuvvetli=round(np.abs(r - g)[b].mean(), 2) if b.sum() else None, carpan_sacilim=round(10 ** np.std(lr), 2))
        out[name][e] = q; print(f"   {e:44s}", q)
    # Karma ile bugünkü arasındaki MAE farkı, gün bloklu bootstrap yerine 6 saatlik blok
    bl = (S[:, 1] // 21600).astype(int); u = np.unique(bl[w]); D = np.abs(S[:, 5 + 5] - g) - np.abs(S[:, 5] - g); D2 = np.abs(S[:, 6] - g) - np.abs(S[:, 5] - g)
    for nm, dd in (("karma(0.6) − bugünkü", D), ("Z+10,3 − bugünkü", D2)):
        ss = np.array([dd[w & (bl == a)].sum() for a in u]); nn = np.array([(w & (bl == a)).sum() for a in u])
        bs = [ss[i].sum() / nn[i].sum() for i in (rs.integers(0, len(u), len(u)) for _ in range(2000))]
        out[name][f"ΔMAE {nm}"] = [round(dd[w].mean(), 2), round(np.percentile(bs, 5), 2), round(np.percentile(bs, 95), 2)]; print("   ΔMAE ıslak", nm, out[name][f"ΔMAE {nm}"])

# LCA − PFO
from cynowcast.composite.merge import to_grid
from cynowcast.composite.series import pairs
from cynowcast.ingest.gamic import read_volume
from cynowcast.qc.clutter import apply_clutter_v2
D, F = [], []
P = [x for x in pairs() if x[1] and x[2]][::7]
for n, (t, l, p) in enumerate(P):
    try:
        a, b = (to_grid(read_volume(x, ("Zh",), 3)) for x in (l, p))
        apply_clutter_v2(a); apply_clutter_v2(b)
    except Exception as ex:
        continue
    for i in range(3):
        for j in range(3):
            ok = (np.abs(a.h[i] - b.h[j]) < 250) & (np.maximum(a.h[i], b.h[j]) < 2500) & (a.cbb[i] < .05) & (b.cbb[j] < .05)
            s = (a.dbz[i] + b.dbz[j]) / 2
            ok &= (s > 16) & (a.dbz[i] > -5) & (b.dbz[j] > -5)
            if ok.any():
                D.append((a.dbz[i] - b.dbz[j])[ok]); F.append(np.full(ok.sum(), n))
if D:
    D, F = np.concatenate(D), np.concatenate(F); m = [np.median(D[F == f]) for f in np.unique(F) if (F == f).sum() >= 30]
    print(f"\nLCA − PFO: piksel {D.size}, kare {len(m)}: medyan {np.median(D):+.1f} dB, kare medyanlarının 10–90'ı {np.percentile(m, [10, 90]).round(1)}")
    out["LCA−PFO dB"] = [round(float(np.median(D)), 1), *np.percentile(m, [10, 90]).round(1).tolist()]
(Path(__file__).parent / "results/exp019.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
