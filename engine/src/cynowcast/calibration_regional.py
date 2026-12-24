"""Bölgesel şiddet kalibrasyonu (EXP-016) — kuzey için ayrı MFB ofseti, veriye göre büzülmüş.

Genel MFB (calibration.py) yalnızca güneydeki DoM AWS'den hesaplanır. Kuzeyde (Girne, Lefkoşa) yağış ölçer
olarak Netatmo kullanılır: saatlik çift G = h1 (mm), R = o saatteki ürünlerde noktadaki ham R ortalaması.

  ofset_bölge = g + w·(tahmin − g),   w = n / (n + N0),  n < MIN_N ise w = 0
  g = genel ofset (current_offset_db), tahmin = 10·b·medyan log10(G/R) (ıslak çiftler)
Yalnızca ŞİDDETE uygulanır (P eşiği ham ≥ 0.1 mm/h, değişmez): API nokta serisinde
r_p10/p50/p90 × factor(lat) (harita kareleri genel ofsetle kalır).
Kuzey ağırlığı enleme göre yumuşak: lat ≤ 35.05 → 0, ≥ 35.15 → 1.

Çiftler: data/cache/regional_pairs.jsonl (arşivden tohum: seed_from_exp015; canlı: update(), verify döngüsü).
Çıktı : data/cache/calibration_regional.json
"""
from __future__ import annotations

import json
import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np

from cynowcast.config import DATA_DIR

PAIRS = DATA_DIR / "cache" / "regional_pairs.jsonl"
OUT = DATA_DIR / "cache" / "calibration_regional.json"
B = 1.6
G_MIN, R_MIN = 0.3, 0.05
N0, MIN_N = 30, 10
WINDOW_D = 30
LAT_LO, LAT_HI = 35.05, 35.15
_cache: dict = {"mtime": None, "d": None}


def _region(lat: float) -> str:
    return "north" if lat > 35.1 else "south"


def _load_pairs() -> list[dict]:
    if not PAIRS.exists():
        return []
    seen, out = set(), []
    for l in PAIRS.read_text().splitlines():
        r = json.loads(l)
        k = (r["site"], r["T"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def _append(rows: list[dict]) -> int:
    have = {(r["site"], r["T"]) for r in _load_pairs()}
    new = [r for r in rows if (r["site"], r["T"]) not in have]
    if new:
        PAIRS.parent.mkdir(parents=True, exist_ok=True)
        with PAIRS.open("a") as f:
            for r in new:
                f.write(json.dumps(r) + "\n")
    return len(new)


def estimate(pairs: list[dict], g: float, now: float | None = None) -> dict:
    now = now or datetime.now(timezone.utc).timestamp()
    out = {"global_db": round(g, 2), "regions": {}}
    by = defaultdict(list)
    for p in pairs:
        if p["g"] >= G_MIN and p["r"] > R_MIN and now - p["T"] <= WINDOW_D * 86400:
            by[_region(p["lat"])].append(math.log10(p["g"] / p["r"]))
    for reg in ("north", "south"):
        lr = np.array(by.get(reg, []))
        n = int(lr.size)
        est = float(10 * B * np.median(lr)) if n else None
        w = n / (n + N0) if n >= MIN_N else 0.0
        off = g + w * ((est if est is not None else g) - g)
        out["regions"][reg] = {"n": n, "estimate_db": None if est is None else round(est, 2), "weight": round(w, 3),
                               "offset_db": round(off, 2)}
    return out


def update() -> dict:
    """Canlı çiftleri ekle (doğrulama günlüğü + Netatmo), kestirimi yenile, yaz."""
    from cynowcast.calibration import current_offset_db
    rows = live_pairs()
    n_new = _append(rows)
    d = estimate(_load_pairs(), current_offset_db())
    d["updated"] = datetime.now(timezone.utc).isoformat()
    d["new_pairs"] = n_new
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1))
    tmp.replace(OUT)
    return d


def live_pairs(days: int = 2) -> list[dict]:
    """verify/fc günlüğündeki ham gözlem (obs_raw[0]) ile Netatmo h1 → saatlik çiftler."""
    vdir = DATA_DIR / "verify"
    rad = defaultdict(list)  # site → [(t0, raw)]
    for p in sorted((vdir / "fc").glob("*.jsonl"))[-days:]:
        for l in p.read_text().splitlines():
            r = json.loads(l)
            if r["site"].startswith("na:") and r.get("obs_raw") is not None:
                rad[r["site"]].append((datetime.fromisoformat(r["t0"]).timestamp(), r["obs_raw"], r["lat"]))
    out = []
    for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl"))[-days:]:
        seen = set()
        for l in p.read_text().splitlines():
            q = json.loads(l)
            s = f"na:{q['sid']}"
            if q.get("h1") is None or s not in rad:
                continue
            hr = round(q["t"] / 3600)
            if abs(q["t"] - hr * 3600) > 360 or (s, hr) in seen:
                continue
            seen.add((s, hr))
            T = hr * 3600
            v = [x for t, x, _ in rad[s] if T - 3600 < t <= T and x is not None]
            if len(v) >= 4:
                out.append({"site": s, "T": T, "g": q["h1"], "r": float(np.mean(v)), "lat": q["lat"], "src": "live"})
    return out


def seed_from_exp015() -> int:
    """Arşivden tohum çiftler (experiments/results/exp015_points.npz, varyant B)."""
    from pathlib import Path
    f = Path(__file__).resolve().parents[3] / "experiments" / "results" / "exp015_points.npz"
    d = np.load(f)  # kendi ürettiğimiz dosya; dizgi dizileri unicode (pickle gerekmez)
    ids = list(d["ids"])
    TS = np.array([datetime.fromisoformat(t).timestamp() for t in d["times"]])
    rp = d["rpix"][1].astype(np.float32)
    rows = []
    for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
        seen = set()
        for l in p.read_text().splitlines():
            q = json.loads(l)
            s = f"na:{q['sid']}"
            if q.get("h1") is None or s not in ids:
                continue
            hr = round(q["t"] / 3600)
            if abs(q["t"] - hr * 3600) > 360 or (s, hr) in seen:
                continue
            seen.add((s, hr))
            T = hr * 3600
            w = np.flatnonzero((TS > T - 3600) & (TS <= T))
            if len(w) < 4:
                continue
            v = rp[w, ids.index(s)]
            if np.isnan(v).mean() > 0.5:
                continue
            rows.append({"site": s, "T": T, "g": q["h1"], "r": float(np.nanmean(v)), "lat": q["lat"], "src": "exp015"})
    return _append(rows)


def _load_out() -> dict | None:
    try:
        m = OUT.stat().st_mtime
    except FileNotFoundError:
        return None
    if _cache["mtime"] != m:
        _cache.update(mtime=m, d=json.loads(OUT.read_text()))
    return _cache["d"]


def factor(lat: float, global_db: float) -> float:
    """Nokta şiddetine çarpan: 10^((ofset_bölge − genel)/(10·b)). Kestirim yoksa 1."""
    d = _load_out()
    if not d:
        return 1.0
    w_n = min(max((lat - LAT_LO) / (LAT_HI - LAT_LO), 0.0), 1.0)
    regs = d["regions"]
    # güneyde genel ofset zaten AWS'den: güney bölge ofseti yalnızca bilgi amaçlı → genel kullanılır
    off = w_n * regs["north"]["offset_db"] + (1 - w_n) * global_db
    return float(10 ** ((off - global_db) / (10 * B)))


if __name__ == "__main__":  # python -m cynowcast.calibration_regional [seed]
    import sys
    if sys.argv[1:2] == ["seed"]:
        print("tohum çift:", seed_from_exp015())
    print(json.dumps(update(), indent=1))
