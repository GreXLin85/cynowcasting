"""Ortalama alan sapması (MFB) — AWS 10 dk yağışına karşı radar kalibrasyon ofseti.

ofset_dB = medyan 10·b·log10(G / R)  (R ∝ Z^(1/b) olduğundan)
Ofset yalnızca ŞİDDETE uygulanır; yağış maskesi ham ≥ 7 dBZ'de kalır (series.dbz_to_rain).
Yalnızca yeterli ıslak örnek varsa (n ≥ MIN_WET, ΣG ≥ MIN_SUM) güncellenir;
aksi hâlde CAL_PRIOR_DB kullanılır. Sınır: [CLIP_LO, CLIP_HI]. Bkz. ADR-005.

update(): data/aws/obs.jsonl'deki yeni 10 dk pencereleri, o pencereye düşen
ofsetsiz kompozitlerle eşleştirir → data/cache/gauge_pairs.jsonl; son WINDOW_H
saatteki ıslak çiftlerden ofseti hesaplar → data/cache/calibration.json.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone

import numpy as np

from cynowcast.config import CAL_PRIOR_DB, DATA_DIR

PATH = DATA_DIR / "cache" / "calibration.json"
PAIRS = DATA_DIR / "cache" / "gauge_pairs.jsonl"
MIN_WET, MIN_SUM = 15, 5.0
CLIP_LO, CLIP_HI = -5.0, 20.0
WINDOW_H = 72
WET_MM10 = 0.2
MAX_STATION_M = 800  # yüksek (Troodos) istasyonlar: blokaj + orografik artış
A, B = 200.0, 1.6


def current_offset_db() -> float:
    if PATH.exists():
        d = json.loads(PATH.read_text())
        if d.get("used") and d.get("offset_db") is not None:
            return float(min(max(d["offset_db"], CLIP_LO), CLIP_HI))
    return CAL_PRIOR_DB


def mfb(pairs: list[dict], b: float = B, heights: dict | None = None) -> dict:
    """Sağlam MFB: medyan 10·b·log10(G/R), G ≥ WET_MM10 ve R > 0 olan çiftler, istasyon ≤ MAX_STATION_M.

    Oran-toplamı (ΣG/ΣR) birkaç dağ istasyonunun orografik artışına çok duyarlı (ADR-005); medyan değil.
    """
    heights = heights or {}
    ok = [p for p in pairs if heights.get(p["station"], 0) <= MAX_STATION_M]
    wet = [p for p in ok if p["gauge_mm10"] >= WET_MM10]
    both = sorted(10 * b * math.log10(p["gauge_mm10"] / p["radar_mm10"]) for p in wet if p["radar_mm10"] > 0)
    sg = sum(p["gauge_mm10"] for p in wet)
    sr = sum(p["radar_mm10"] for p in wet)
    med = both[len(both) // 2] if both else None
    pod = sum(p["radar_mm10"] > 0 for p in wet) / len(wet) if wet else None
    return {"n_pairs": len(ok), "n_wet": len(both), "sum_gauge": round(sg, 2), "sum_radar0": round(sr, 3),
            "offset_db": None if med is None else round(med, 2),
            "offset_sumratio_db": round(10 * b * math.log10(sg / sr), 2) if sg > 0 and sr > 0 else None,
            "pod_raw": None if pod is None else round(pod, 3)}


def update() -> dict:
    from cynowcast.composite.grid import GRID
    from cynowcast.composite.series import build_frame, engine_options, pairs as radar_pairs

    obs_path = DATA_DIR / "aws" / "obs.jsonl"
    st_path = DATA_DIR / "aws" / "stations.json"
    if not obs_path.exists() or not st_path.exists():
        return {}
    stations = {s["station_name"]: s for s in json.loads(st_path.read_text())}
    done = set()
    old = []
    if PAIRS.exists():
        old = [json.loads(line) for line in PAIRS.read_text().splitlines() if line]
        done = {p["end"] for p in old}
    P = radar_pairs()
    opt = engine_options()
    times = np.array([t.timestamp() for t, _, _ in P])
    new = []
    for line in obs_path.read_text().splitlines():
        rec = json.loads(line)
        if rec["end_utc"] in done:
            continue
        end = datetime.fromisoformat(rec["end_utc"]).timestamp()
        sel = np.flatnonzero((times > end - 600) & (times <= end))
        if not sel.size:
            if times.size and times.max() > end + 1800:
                done.add(rec["end_utc"])  # radar boşluğu: bir daha deneme
            continue
        frs = [build_frame(*P[k], opt) for k in sel]  # motorla aynı kompozit (EXP-020: eskiden DEFAULT idi)
        for o in rec["obs"]:
            s, g = stations.get(o["station_name"]), o.get("station_rain")
            if s is None or g is None or g < 0:
                continue
            i, j = GRID.index(s["station_latitude"], s["station_longitude"])
            if not (1 <= i < GRID.n - 1 and 1 <= j < GRID.n - 1):
                continue
            zz = np.array([f.dbz[i - 1:i + 2, j - 1:j + 2] for f in frs])
            if np.isnan(zz).all():
                continue  # radar görmüyor
            z = np.nanmean(10 ** (zz / 10))
            r = (z / A) ** (1 / B) / 6.0 if 10 * math.log10(max(z, 1e-9)) >= 7 else 0.0
            new.append({"end": rec["end_utc"], "station": o["station_name"], "gauge_mm10": float(g),
                        "radar_mm10": round(float(r), 4)})
    if new:
        with PAIRS.open("a") as f:
            for p in new:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
    cutoff = datetime.now(timezone.utc) - timedelta(hours=WINDOW_H)
    recent = [p for p in old + new if datetime.fromisoformat(p["end"]) >= cutoff]
    out = mfb(recent, heights={k: v.get("height", 0) for k, v in stations.items()}) | {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "window_h": WINDOW_H, "prior_db": CAL_PRIOR_DB}
    out["used"] = out["n_wet"] >= MIN_WET and out["sum_gauge"] >= MIN_SUM and out["offset_db"] is not None
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    print(json.dumps(update(), indent=1))
