"""Kompozit değişince kalibrasyon çiftlerini yeni kompozitle yeniden kur → data/cache/new_* (canlı dosyalara dokunmaz)."""
import json
from datetime import datetime, timedelta, timezone
import numpy as np
import cynowcast.calibration as c, cynowcast.calibration_regional as r
from cynowcast.config import DATA_DIR
C = DATA_DIR / "cache"; cut = datetime.now(timezone.utc) - timedelta(hours=c.WINDOW_H + 2)
old = [json.loads(l) for l in c.PAIRS.read_text().splitlines()]
c.PAIRS, c.PATH = C / "new_gauge_pairs.jsonl", C / "new_calibration.json"
c.PAIRS.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in old if datetime.fromisoformat(p["end"]) < cut))
print(c.update())
d = np.load("../experiments/results/exp020_points.npz"); ids = list(d["ids"]); T = d["t"]; S = d["S"][..., 6].astype(np.float32); H = d["H"]
L, P = S[:, 0], S[:, 1]; z = np.where(np.isfinite(L), np.where(np.isfinite(P) & (H[:, 1] <= 3500), np.fmax(L, P), L), P)
R = np.where(z < 7, 0, (10 ** (z / 10) / 200) ** .625); R[~np.isfinite(z)] = np.nan
rows = []; miss = 0
for q in r._load_pairs():
    w = (T > q["T"] - 3600) & (T <= q["T"]); v = R[w, ids.index(q["site"])] if q["site"] in ids else np.array([])
    if len(v) >= 4 and np.isnan(v).mean() <= .5: rows.append({**q, "r": float(np.nanmean(v)), "src": "exp020"})
    else: miss += 1
(C / "new_regional_pairs.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
print("bölgesel çift", len(rows), "atılan", miss, r.estimate(rows, json.loads(c.PATH.read_text())["offset_db"]), "| eski:", r.estimate(r._load_pairs(), 14.04)["regions"])
