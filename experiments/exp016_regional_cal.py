"""EXP-016: bölgesel şiddet kalibrasyonu — kuzey (Netatmo) ve güney (AWS) için ayrı MFB ofseti.

Girdi: experiments/results/exp015_points.npz (varyant B = operasyonel clutter v2, ham R, ofsetsiz).
Saatlik çift: G = yağış ölçer (Netatmo h1 / AWS 6×10 dk toplamı), R = (T−60, T] karelerinde pikseldeki ham R ortalaması.
Islak çift: G ≥ G_MIN ve R > 0.05.  Ofset_dB = 10·b·medyan log10(G/R)  (b = 1.6).
Kullanım (engine/ içinden): uv run python ../experiments/exp016_regional_cal.py
"""
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR

R_ = Path(__file__).resolve().parent / "results"
d = np.load(R_ / "exp015_points.npz", allow_pickle=True)
ids = list(d["ids"]); col = {s: i for i, s in enumerate(ids)}
TS = np.array([datetime.fromisoformat(t).timestamp() for t in d["times"]])
rpix = d["rpix"][1].astype(np.float32)  # B
rng = d["rng"]
B, G_MIN = 1.6, 0.3
LAT = {}


def radar_acc(T, c):
    w = np.flatnonzero((TS > T - 3600) & (TS <= T))
    if len(w) < 4:
        return None
    v = rpix[w, c]
    return None if np.isnan(v).mean() > 0.5 else float(np.nanmean(v))


pairs = []
na = defaultdict(list)
for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
    for l in p.read_text().splitlines():
        q = json.loads(l)
        LAT[f"na:{q['sid']}"] = q["lat"]
        if q.get("h1") is not None:
            na[q["sid"]].append((q["t"], q["h1"]))
for sid, v in na.items():
    s = f"na:{sid}"
    if s not in col:
        continue
    seen = set()
    for t, h1 in sorted(v):
        hr = round(t / 3600)
        if abs(t - hr * 3600) > 360 or hr in seen:
            continue
        seen.add(hr)
        r = radar_acc(t, col[s])
        if r is not None:
            pairs.append(dict(src="Netatmo", site=s, T=t, g=h1, r=r, lat=LAT[s], rng=float(rng[col[s]])))
aws = defaultdict(dict)
for l in (DATA_DIR / "aws" / "obs.jsonl").read_text().splitlines():
    w = json.loads(l)
    t = datetime.fromisoformat(w["end_utc"]).timestamp()
    for o in w["obs"]:
        if o.get("station_rain") is not None and o["station_rain"] >= 0:
            aws[o["station_name"]][t] = o["station_rain"]
for name, v in aws.items():
    s = f"aws:{name}"
    if s not in col:
        continue
    for t in v:
        if int(t) % 3600:
            continue
        win = [v.get(t - 600 * i) for i in range(6)]
        if any(x is None for x in win):
            continue
        r = radar_acc(t, col[s])
        if r is not None:
            pairs.append(dict(src="AWS", site=s, T=t, g=sum(win), r=r, lat=None, rng=float(rng[col[s]])))

wet = [x for x in pairs if x["g"] >= G_MIN and x["r"] > 0.05]
rs = np.random.default_rng(0)


def off(sel):
    lr = np.log10(np.array([x["g"] / x["r"] for x in sel]))
    bs = [np.median(rs.choice(lr, lr.size)) for _ in range(1000)]
    return {"n": len(sel), "n_sites": len({x["site"] for x in sel}), "offset_db": round(float(10 * B * np.median(lr)), 1),
            "ci90_db": [round(float(10 * B * np.percentile(bs, 5)), 1), round(float(10 * B * np.percentile(bs, 95)), 1)],
            "iqr_db": round(float(10 * B * np.subtract(*np.percentile(lr, [75, 25]))), 1)}


groups = {
    "Netatmo kuzey (lat > 35.1)": [x for x in wet if x["src"] == "Netatmo" and x["lat"] > 35.1],
    "Netatmo güney": [x for x in wet if x["src"] == "Netatmo" and x["lat"] <= 35.1],
    "AWS (güney)": [x for x in wet if x["src"] == "AWS"],
    "AWS < 40 km": [x for x in wet if x["src"] == "AWS" and x["rng"] < 40],
}
out = {}
print(f"ıslak çift (G ≥ {G_MIN} mm, R > 0.05): {len(wet)}")
for g, sel in groups.items():
    if len(sel) >= 5:
        out[g] = off(sel)
        print(f"  {g:28s} {out[g]}")
    else:
        print(f"  {g:28s} n={len(sel)} (yetersiz)")
(R_ / "exp016.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
