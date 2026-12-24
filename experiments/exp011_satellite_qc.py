"""EXP-011: MTG uydu verisiyle radar kalite kontrolü (açık gökyüzünde yankı = sahte) ve yıldırım.

Girdi: data/modal/frames_priority.npz (ofsetsiz kompozit), data/eumetsat/{clm,li}/*.npz
       (cynowcast.ingest.eumetsat backfill), data/cache/gauge_pairs.jsonl, data/aws/stations.json
Çıktı: experiments/results/exp011.json, docs/experiments/fig/exp011_*.png
Kullanım (engine/ içinden): uv run python ../experiments/exp011_satellite_qc.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_erosion, uniform_filter

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR
from cynowcast.qc.geometry import radar_lookup

ROOT = Path(__file__).resolve().parents[1]
E = DATA_DIR / "eumetsat"
WET = 7.0  # dBZ, operasyonel maske


def slot(t: datetime, lag: int = 0) -> datetime:
    t = t.astimezone(timezone.utc).replace(tzinfo=None, second=0, microsecond=0)
    return t.replace(minute=t.minute - t.minute % 10) - timedelta(minutes=10 * lag)


def load(kind, t):
    p = E / kind / f"{t:%Y%m%d%H%M}.npz"
    if not p.exists():
        return None
    d = np.load(p)
    return d["cloud_state"] if kind == "clm" else d["flashes"]


def clear_mask(cs, erode_km):
    clear = cs == 1
    return binary_erosion(clear, iterations=erode_km) if erode_km else clear


_d = np.load(ROOT / "data/modal/frames_priority.npz")
times = [datetime.fromisoformat(t) for t in _d["times"]]
DBZ = _d["dbz"]  # (N, 512, 512) float16 — bir kez aç (NpzFile her erişimde yeniden açar)
lon, lat = GRID.lonlat
L = radar_lookup("LCA")
lca_ok = np.zeros(lat.shape, bool)
for k in range(5):
    lca_ok |= (L[f"cbb{k}"] < 0.5) & (L[f"h{k}"] < 5000)

out = {"per_lag": {}, "by_hour": {}, "examples": []}
for lag in (0, 1, 2):
    for erode in (0, 5, 10):
        n_echo = n_echo_clear = n_strong = n_strong_clear = 0
        n_frames = 0
        clear_lca = clear_pfo = 0
        for k, t in enumerate(times):
            cs = load("clm", slot(t, lag))
            if cs is None:
                continue
            z = DBZ[k].astype(np.float32)
            echo = np.nan_to_num(z, nan=-99) >= WET
            strong = np.nan_to_num(z, nan=-99) >= 30
            cm = clear_mask(cs, erode)
            n_frames += 1
            n_echo += echo.sum(); n_echo_clear += (echo & cm).sum()
            n_strong += strong.sum(); n_strong_clear += (strong & cm).sum()
            clear_lca += (echo & cm & lca_ok).sum(); clear_pfo += (echo & cm & ~lca_ok).sum()
            if lag == 0 and erode == 5:
                h = t.hour
                b = out["by_hour"].setdefault(h, [0, 0])
                b[0] += int(echo.sum()); b[1] += int((echo & cm).sum())
        out["per_lag"][f"lag{lag}_erode{erode}"] = {
            "frames": n_frames, "echo_px": int(n_echo), "echo_in_clear": round(n_echo_clear / max(n_echo, 1), 4),
            "strong30_in_clear": round(n_strong_clear / max(n_strong, 1), 4),
            "clear_echo_share_lca_region": round(clear_lca / max(clear_lca + clear_pfo, 1), 3)}
        print(lag, erode, out["per_lag"][f"lag{lag}_erode{erode}"], flush=True)
out["by_hour"] = {h: round(v[1] / max(v[0], 1), 4) for h, v in sorted(out["by_hour"].items())}

# Bağımsız doğrulama: AWS — radar ıslak dediğinde istasyon ölçümü (açık vs bulutlu gökyüzü)
st = {s["station_name"]: (s["station_latitude"], s["station_longitude"]) for s in json.loads((DATA_DIR / "aws/stations.json").read_text())}
rows = [json.loads(l) for l in open(DATA_DIR / "cache/gauge_pairs.jsonl")]
agg = {}
for r in rows:
    if r["station"] not in st or r["radar_mm10"] <= 0:
        continue
    t_end = datetime.fromisoformat(r["end"])
    cs = load("clm", slot(t_end - timedelta(minutes=5)))
    if cs is None:
        continue
    i, j = GRID.index(*st[r["station"]])
    win = cs[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3]
    state = "açık" if (win == 1).all() else ("bulutlu" if (win != 1).all() else "karışık")
    a = agg.setdefault(state, [0, 0])
    a[0] += 1; a[1] += r["gauge_mm10"] > 0
out["aws_radar_wet"] = {k: {"n": v[0], "gauge_wet_frac": round(v[1] / max(v[0], 1), 3)} for k, v in agg.items()}
print("AWS:", out["aws_radar_wet"])

# Yıldırım: radar gözlem alanındaki yıldırımların güçlü yankıya yakınlığı (paralaks için geniş tolerans)
from scipy.ndimage import maximum_filter
lt = {}
fl_tot = fl_obs = 0.0
for k, t in enumerate(times):
    li = load("li", slot(t))
    if li is None or li.sum() == 0:
        continue
    zf = DBZ[k].astype(np.float32); obs = np.isfinite(zf); z = np.nan_to_num(zf, nan=-99)
    fl_tot += li.sum(); fl_obs += li[obs].sum()
    for tol in (4, 15, 30):
        for thr in (20, 30, 35):
            r = lt.setdefault(f"tol{tol}km_ge{thr}dbz", [0.0, 0.0])
            r[0] += li[obs].sum(); r[1] += li[obs & (maximum_filter(z, 2 * tol + 1) >= thr)].sum()
out["lightning"] = {"flash_sum_domain": round(float(fl_tot), 1), "flash_sum_radar_observed": round(float(fl_obs), 1),
                    "near_echo_frac": {k: round(v[1] / max(v[0], 1), 3) for k, v in lt.items()}}
print("LI:", out["lightning"])
(ROOT / "experiments/results/exp011.json").write_text(json.dumps(out, indent=1))
