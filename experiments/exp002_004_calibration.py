"""EXP-002/004: zayıflama düzeltmesi, radarlar arası sapma ve AWS'ye karşı kalibrasyon.

1) Örtüşme bölgesi: her iki radar da gözlüyor, ikisi de ıslak (>15 dBZ),
   ışın yükseklik farkı < 1 km, CBB < 0.3 → median(LCA − PFO) dB.
2) AWS: 10 dk istasyon yağışı vs aynı penceredeki radar QPE (3x3 px ortalama).
   Z-R (a,b) ve dB ofseti tarandı; log-hata ve toplam oranı raporlanır.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.composite.grid import GRID
from cynowcast.composite.merge import lowest_usable, to_grid
from cynowcast.composite.series import Options, build_frame, pairs
from cynowcast.ingest.gamic import read_volume
from cynowcast.qc.clutter import apply_static_clutter

out = {}
P = pairs()
last = int(sys.argv[1]) if len(sys.argv) > 1 else 60
P = P[-last:]

# ---------- 1) radarlar arası sapma ----------
for atten in (False, True):
    diffs = []
    for t, l, p in P:
        if l is None or p is None:
            continue
        moms = ("Zh", "PHIDP") if atten else ("Zh",)
        gl = to_grid(read_volume(l, moms), atten=atten); apply_static_clutter(gl)
        gp = to_grid(read_volume(p, moms), atten=atten); apply_static_clutter(gp)
        zl, hl, cl = lowest_usable(gl, 0.3, pbb_correct=True)
        zp, hp, cp = lowest_usable(gp, 0.3, pbb_correct=True)
        m = (zl > 15) & (zp > 15) & (np.abs(hl - hp) < 1000)
        if m.sum() > 0:
            diffs.append(zl[m] - zp[m])
    d = np.concatenate(diffs) if diffs else np.array([])
    out[f"lca_minus_pfo_atten{int(atten)}"] = {
        "n_px": int(d.size), "median_db": float(np.median(d)) if d.size else None,
        "iqr_db": [float(np.percentile(d, 25)), float(np.percentile(d, 75))] if d.size else None}
    print("atten", atten, out[f"lca_minus_pfo_atten{int(atten)}"], flush=True)

# ---------- 2) AWS kıyası ----------
st = {s["station_name"]: s for s in json.loads((DATA_DIR / "aws" / "stations.json").read_text())}
obs = [json.loads(l) for l in open(DATA_DIR / "aws" / "obs.jsonl")]
times = np.array([t.timestamp() for t, _, _ in P])
rows = []
for atten in (False, True):
    opt = Options(atten=atten)
    for rec in obs:
        end = datetime.fromisoformat(rec["end_utc"])
        sel = [k for k, ts in enumerate(times) if end.timestamp() - 900 <= ts <= end.timestamp() + 60]
        if not sel:
            continue
        frs = [build_frame(*P[k], opt) for k in sel]
        for o in rec["obs"]:
            s = st.get(o["station_name"])
            g = o.get("station_rain")
            if s is None or g is None or g < 0:
                continue
            i, j = GRID.index(s["station_latitude"], s["station_longitude"])
            if not (1 <= i < GRID.n - 1 and 1 <= j < GRID.n - 1):
                continue
            zz = np.array([f.dbz[i - 1:i + 2, j - 1:j + 2] for f in frs])
            if np.isnan(zz).all():
                continue
            z_lin = np.nanmean(10 ** (zz / 10))
            rows.append({"atten": atten, "station": o["station_name"], "end": rec["end_utc"],
                         "gauge_mm10": g, "z_lin": float(z_lin)})
print("AWS pairs", len(rows))
res = []
for atten in (False, True):
    R = [r for r in rows if r["atten"] == atten]
    if not R:
        continue
    g = np.array([r["gauge_mm10"] for r in R])
    zl = np.array([r["z_lin"] for r in R])
    wet = g >= 0.2
    for a, b in ((200, 1.6), (300, 1.4), (250, 1.2)):
        for off in (0, 5, 10, 15):
            rr = ((zl * 10 ** (off / 10)) / a) ** (1 / b) / 6.0  # mm/10dk
            ratio = rr[wet].sum() / max(g[wet].sum(), 1e-6)
            pod = float(((rr >= 0.1) & wet).sum() / max(wet.sum(), 1))
            far = float(((rr >= 0.1) & (g < 0.1)).sum() / max((rr >= 0.1).sum(), 1))
            res.append({"atten": atten, "zr": f"{a}/{b}", "offset_db": off, "n_wet": int(wet.sum()),
                        "n": len(R), "sum_ratio": round(float(ratio), 3), "pod": round(pod, 3), "far": round(far, 3)})
out["aws"] = res
for r in res:
    print(r)
Path("../experiments/results").mkdir(exist_ok=True, parents=True)
Path("../experiments/results/exp002_004.json").write_text(json.dumps(out, indent=1))
