"""EXP-021: parazit filtresi kapalı (exp020 union3500) / açık kompozitle üretilen 60 dk tahminlerin yer ölçerlerle puanlanması (verify/report.py ile aynı olay tanımı)."""
import json, pickle
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from cynowcast.verify.report import _aws, _netatmo

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

H = Path(__file__).resolve().parent / "results"
F = {"off": pickle.loads((H / "exp020_fc.pkl").read_bytes())["union3500"], "rfi": pickle.loads((H / "exp021_fc.pkl").read_bytes())}   # kendi Modal çıktılarımız
d = np.load(H / "exp020_points.npz"); lat = dict(zip(d["ids"], d["latlon"][:, 0]))
na, aws = _netatmo(), _aws(); V = list(F); ts = sorted(set.intersection(*(set(F[v]) for v in V)))
rows = []
for t in ts:
    a = datetime.fromisoformat(t).timestamp(); sites = set().union(*(F[v][t].keys() for v in V))
    for s in sites:
        src, key = s.split(":", 1)
        w = na.get(key) if src == "na" else aws.get(key) if src == "aws" else None
        if w is None: continue
        x = w[(w[:, 0] > a) & (w[:, 0] <= a + 3600)]
        if len(x) < (6 if src == "na" else 4): continue
        pre = w[(w[:, 0] > a - 900) & (w[:, 0] <= a)]
        P = [np.asarray(F[v][t][s][0])[:61] if s in F[v][t] else np.zeros(61) for v in V]
        rows.append((a, lat[s] > 35.25, (x[:, 1] > 0).any(), len(pre) > 0 and not (pre[:, 1] > 0).any(), *[p.max() for p in P]))
R = np.array(rows, float); t, north, y, drynow = R[:, 0], R[:, 1] > 0, R[:, 2] > 0, R[:, 3] > 0; P = R[:, 4:]
cut = np.median(t[y]); B = t > cut; bl = (t // 21600).astype(int); rs = np.random.default_rng(0); out = {}
print("vaka", len(ts), "çift", len(R), "ıslak", y.sum(), "bölme", datetime.utcfromtimestamp(cut))


def st(m, p, thr=.5):
    h = p >= thr; a, b, c = (h & y & m).sum(), (~h & y & m).sum(), (h & ~y & m).sum()
    return dict(POD=a / max(a + b, 1), FAR=c / max(a + c, 1), CSI=a / max(a + b + c, 1), Brier=((p - y)[m] ** 2).mean(), ort_P=p[m].mean(), ort_y=y[m].mean())


for nm, m in (("hepsi/ilk yarı", ~B), ("hepsi/ikinci yarı", B), ("şu an kuru/ikinci yarı", B & drynow), ("kuzey/tümü", north), ("kuzey/ikinci yarı", north & B)):
    print(f"\n{nm}: n {m.sum()} ıslak {(y&m).sum()}"); u = np.unique(bl[m])
    for i, v in enumerate(V):
        s = st(m, P[:, i]); e = {k: round(float(x), 3) for k, x in s.items()}
        if i:
            dB, dC = [], []
            for _ in range(1000):
                w = np.bincount(rs.integers(0, len(u), len(u)), minlength=len(u))[np.searchsorted(u, bl[m])]
                dB.append((w * ((P[m, i] - y[m]) ** 2 - (P[m, 0] - y[m]) ** 2)).sum() / max(w.sum(), 1)); c = []
                for q in (i, 0):
                    h = P[m, q] >= .5; c.append((w * (h & y[m])).sum() / max((w * (h | y[m])).sum(), 1))
                dC.append(c[0] - c[1])
            e |= {"dBrier_ga": np.percentile(dB, [5, 95]).round(4).tolist(), "dCSI_ga": np.percentile(dC, [5, 95]).round(3).tolist()}
        out[f"{nm}|{v}"] = e; print("  ", f"{v:10s}", e)
(H / "exp021_fcscore.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

# Girne ölçeri (IKYRENIA2, elle okunan 15 dk satırlar; 13 Ara 12 UTC – 16 Ara 08 UTC)
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from exp018_bot_replay import wet_between
from datetime import timedelta
G = [(datetime.fromisoformat(t), t) for t in ts if "2026-12-13T12" <= t < "2026-12-16T08" and "pws:girne" in F[V[0]][t]]
yy = np.array([wet_between(a, a + timedelta(hours=1)) > 0 for a, _ in G]); print("\nGirne ölçeri: n", len(G), "ıslak", yy.sum())
for v in V:
    p = np.array([max(F[v][t].get("pws:girne", ([0],))[0]) for _, t in G]); h = p >= .5
    e = dict(POD=round((h & yy).sum() / max(yy.sum(), 1), 2), FAR=round((h & ~yy).sum() / max(h.sum(), 1), 2), CSI=round((h & yy).sum() / max((h | yy).sum(), 1), 3), Brier=round(((p - yy) ** 2).mean(), 4))
    out[f"girne|{v}"] = e; print("  ", v, e)
(H / "exp021_fcscore.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
