"""EXP-015 (2/2): varyantların (A/B/C/D) radar analizini yer gözlemine karşı puanla.

  SYNOP  : saatlik ww ıslak/kuru  ↔ (T−60, T] karelerinde 2 km içinde ham R ≥ 0.1
  Netatmo: h1 (son 60 dk) > 0     ↔ aynı
  AWS    : 6×10 dk toplam ≥ 0.2 mm ↔ aynı;  şiddet: saatlik birikim log10(G/R) mesafeye göre
Kullanım (engine/ içinden): uv run python ../experiments/exp015_score.py
"""
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.verify.ground import load_synop

R_ = Path(__file__).resolve().parent / "results"
d = np.load(R_ / "exp015_points.npz", allow_pickle=True)
ids = list(d["ids"]); col = {s: i for i, s in enumerate(ids)}
TS = np.array([datetime.fromisoformat(t).timestamp() for t in d["times"]])
rmax, rpix, rng, echo, vpr = d["rmax"].astype(np.float32), d["rpix"].astype(np.float32), d["rng"], d["echo"], d["vpr"]
filled = ~np.isnan(rmax[0]).all(axis=1) | (echo[0] > 0)
VAR = ["A operasyonel", "B clutter v2", "C v2+speckle", "D v2+speckle+VPR", "E v2+VPR", "F v2+VPR+hafif speckle", "G v2+hafif speckle"][:rmax.shape[0]]
print("kare", int(filled.sum()), "/", len(TS))
print("ortalama yankı pikseli (≥7 dBZ):", {v: int(echo[k][filled].mean()) for k, v in enumerate(VAR)})
ok = ~np.isnan(vpr[:, 3])
print("VPR profili olan kare", int(ok.sum()), "| medyan dZ @2/3/4 km:", np.nanmedian(vpr[ok, :3], axis=0).round(1).tolist())


def radar_hour(T, c):
    """(T−60,T] içinde: varyant başına (ıslak?, birikim mm) ya da kapsama yoksa None."""
    w = np.flatnonzero((TS > T - 3600) & (TS <= T) & filled)
    if len(w) < 3:
        return None
    a = rmax[:, w, c]
    if np.isnan(a[0]).all():
        return None
    wet = np.nanmax(np.nan_to_num(a, nan=-1), axis=1) >= 0.1
    acc = np.nanmean(rpix[:, w, c], axis=1)  # mm/h ortalama ≈ 1 saatlik birikim (ham)
    return wet, acc


rows = []
for r in load_synop():
    s = f"synop:{r['sid']}"
    if r["wet"] is None or s not in col:
        continue
    T = datetime.fromisoformat(r["t"]).timestamp()
    x = radar_hour(T, col[s])
    if x:
        rows.append(dict(src="SYNOP", site=s, T=T, y=int(r["wet"]), wet=x[0], acc=x[1], north=r["sid"].startswith("175")))

na = defaultdict(list)
for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
    for l in p.read_text().splitlines():
        q = json.loads(l)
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
        x = radar_hour(t, col[s])
        if x:
            rows.append(dict(src="Netatmo", site=s, T=t, y=int(h1 > 0.05), wet=x[0], acc=x[1], g=h1, north=None))

aws = defaultdict(dict)
p = DATA_DIR / "aws" / "obs.jsonl"
for l in p.read_text().splitlines():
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
        g = sum(win)
        x = radar_hour(t, col[s])
        if x:
            rows.append(dict(src="AWS", site=s, T=t, y=int(g >= 0.2), wet=x[0], acc=x[1], g=g, north=False))

for x in rows:
    x["rng"] = float(rng[col[x["site"]]])


def sc(sel, k):
    y = np.array([x["y"] for x in sel], bool); f = np.array([x["wet"][k] for x in sel], bool)
    h, m, fa = int((f & y).sum()), int((~f & y).sum()), int((f & ~y).sum())
    return dict(n=len(sel), wet=int(y.sum()), hit=h, miss=m, false=fa, pod=round(h / max(h + m, 1), 3),
                far=round(fa / max(h + fa, 1), 3), csi=round(h / max(h + m + fa, 1), 3))


out = {"detection": {}, "intensity": {}}
groups = [("SYNOP tümü", lambda x: x["src"] == "SYNOP"), ("SYNOP kuzey", lambda x: x["src"] == "SYNOP" and x["north"]),
          ("SYNOP güney", lambda x: x["src"] == "SYNOP" and not x["north"]), ("Girne 17510", lambda x: x["site"] == "synop:17510"),
          ("Netatmo", lambda x: x["src"] == "Netatmo"), ("AWS", lambda x: x["src"] == "AWS"),
          ("tümü <60 km", lambda x: x["rng"] < 60), ("tümü ≥60 km", lambda x: x["rng"] >= 60)]
print("\n| Grup | Varyant | n (ıslak) | isabet/kaçan/yanlış | POD | FAR | CSI |\n|---|---|---|---|---|---|---|")
for g, f in groups:
    sel = [x for x in rows if f(x)]
    if not sel:
        continue
    out["detection"][g] = {}
    for k, v in enumerate(VAR):
        s = sc(sel, k)
        out["detection"][g][v] = s
        print(f"| {g} | {v} | {s['n']} ({s['wet']}) | {s['hit']}/{s['miss']}/{s['false']} | {s['pod']} | {s['far']} | {s['csi']} |")

# şiddet: AWS (ve Netatmo) ıslak saatlerde log10(G/R_ham); her varyant kendi MFB'sine göre
print("\nŞiddet (ıslak saat, G ≥ 0.5 mm, R > 0.05): log10(G/R) medyan [mesafe <40 | 40–80 | ≥80 km], yayılım (IQR)")
for src in ("AWS", "Netatmo"):
    out["intensity"][src] = {}
    for k, v in enumerate(VAR):
        sel = [x for x in rows if x["src"] == src and x.get("g", 0) >= 0.5 and x["acc"][k] > 0.05]
        if len(sel) < 10:
            continue
        lr = np.array([np.log10(x["g"] / x["acc"][k]) for x in sel]); rr = np.array([x["rng"] for x in sel])
        bins = [np.median(lr[(rr >= a) & (rr < b)]) if ((rr >= a) & (rr < b)).sum() >= 5 else np.nan for a, b in ((0, 40), (40, 80), (80, 999))]
        slope = np.polyfit(rr, lr, 1)[0] * 100 if len(sel) > 5 else np.nan
        iqr = np.subtract(*np.percentile(lr, [75, 25]))
        out["intensity"][src][v] = dict(n=len(sel), med=[round(float(b), 2) for b in bins], slope_per100km=round(float(slope), 3), iqr=round(float(iqr), 3))
        print(f"  {src:8s} {v:18s} n={len(sel):3d} medyan {np.round(bins, 2).tolist()}  eğim/100 km {slope:+.2f}  IQR {iqr:.2f}")

gi = [x for x in rows if x["site"] == "synop:17510"]
print("\nGirne radar-ıslak/istasyon-kuru saat sayısı:", {v: sum(1 for x in gi if x["wet"][k] and not x["y"]) for k, v in enumerate(VAR)})
(R_ / "exp015.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
