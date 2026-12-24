"""Yer gözlemiyle doğrulama: SYNOP (OGIMET) ayrıştırma, doğrulama noktaları, tahmin günlüğü.

Gözlem kaynakları
  SYNOP  : Kıbrıs istasyonlarının saatlik raporları (Girne 17510 dahil). "Islak" = raporun
           present weather (ww) koduna göre son ~1 saatte istasyonda yağış var.
  Netatmo: data/netatmo/*.jsonl (ingest/netatmo.py)
  AWS    : data/aws/obs.jsonl (DoM, 10 dk)
Tahmin günlüğü (run.py her üründe çağırır): data/verify/fc/YYYYMMDD.jsonl
  {"t0", "site", "src", "lat", "lon", "P": [P(0..60 dk, 5 dk adım)], "q50": [...], "obs": [...]}

Kullanım: uv run python -m cynowcast.verify.ground loop    # SYNOP'u 30 dk'da bir topla
          uv run python -m cynowcast.verify.ground fetch 2026-12-09T18:00 2026-12-12T20:00
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR

VDIR = DATA_DIR / "verify"
SYNOP_FILE = VDIR / "synop.jsonl"
GIRNE = (35.335, 33.319)

# WMO no → (ad, lat, lon). Koordinatlar NOAA ISD listesinden; Girne OGIMET'ten (daha hassas).
SYNOP_STATIONS = {
    "17510": ("Girne", 35.330, 33.390), "17515": ("Lefkoşa", 35.200, 33.350),
    "17500": ("Güzelyurt", 35.183, 32.983), "17501": ("Lefke", 35.117, 32.850),
    "17505": ("Akdeniz", 35.300, 32.967), "17507": ("Yeşilırmak", 35.167, 32.733),
    "17530": ("Geçitkale", 35.233, 33.733), "17535": ("İskele", 35.283, 33.883),
    "17547": ("Dipkarpaz", 35.583, 34.383), "17550": ("Yenierenköy", 35.533, 34.017),
    "17600": ("Baf", 34.718, 32.486), "17601": ("Akrotiri", 34.590, 32.988),
    "17607": ("Athalassa", 35.150, 33.400), "17609": ("Larnaka", 34.875, 33.625),
}
# ISD'de Lefke 35.817 görünüyor (denizde); gerçek konum ~35.117 32.850 → düzeltildi.

# İnsanlı ww (WMO 4677): son 1 saatte / şimdi istasyonda yağış
_WET_MANNED = set(range(20, 28)) | set(range(50, 100))
_DRY_MANNED = set(range(0, 20)) | {28}  # 29 (gök gürültülü fırtına, yağışlı/yağışsız) belirsiz → None
# Otomatik wawa (WMO 4680)
_WET_AUTO = set(range(21, 26)) | set(range(40, 90)) | set(range(91, 100))


def parse_synop(line: str) -> dict | None:
    """OGIMET getsynop satırı → {sid, t, ix, ww, wet}. wet: True/False/None (belirsiz)."""
    parts = line.strip().split(",")
    if len(parts) < 7 or not parts[6].startswith("AAXX"):
        return None
    sid = parts[0]
    t = datetime(*map(int, parts[1:6]), tzinfo=timezone.utc)
    body = parts[6].rstrip("=").split()
    # AAXX YYGGi IIiii iRixhVV Nddff ...  → bölüm 1 grupları, '333' öncesi
    try:
        k = body.index(sid)
    except ValueError:
        return None
    g = body[k + 1:]
    if not g or len(g[0]) != 5:
        return None
    ix = g[0][1]
    sec1 = g[2:g.index("333")] if "333" in g else g[2:]
    sec1 = [x for x in sec1 if not x.startswith("00")]  # 00fff (rüzgâr ≥ 99) atla
    ww = None
    for x in sec1:
        if re.fullmatch(r"7\d{4}", x):
            ww = int(x[1:3])
            break
    wet = None
    if ix == "1" and ww is not None:
        wet = True if ww in _WET_MANNED else False if ww in _DRY_MANNED else None
    elif ix == "2":
        wet = False
    elif ix == "4" and ww is not None:
        wet = ww in _WET_AUTO
    elif ix in ("5", "6"):
        wet = False
    return {"sid": sid, "t": t.isoformat(), "ix": ix, "ww": ww, "wet": wet}


def fetch_synop(begin: datetime, end: datetime) -> list[dict]:
    out = []
    for block in ("175", "176"):
        u = f"https://www.ogimet.com/cgi-bin/getsynop?block={block}&begin={begin:%Y%m%d%H%M}&end={end:%Y%m%d%H%M}"
        txt = urllib.request.urlopen(u, timeout=120).read().decode("latin-1")
        for line in txt.splitlines():
            r = parse_synop(line)
            # yalnızca tam saat raporları ve bilinen istasyonlar (10 dk'lık otomatik raporlarda ww yok)
            if r and r["sid"] in SYNOP_STATIONS and r["t"][14:16] == "00":
                out.append(r)
        time.sleep(5)  # OGIMET'e nazik ol
    return out


def store_synop(recs: list[dict]) -> int:
    VDIR.mkdir(parents=True, exist_ok=True)
    have = set()
    if SYNOP_FILE.exists():
        for line in SYNOP_FILE.read_text().splitlines():
            r = json.loads(line)
            have.add((r["sid"], r["t"]))
    n = 0
    with open(SYNOP_FILE, "a") as f:
        for r in recs:
            if (r["sid"], r["t"]) not in have:
                f.write(json.dumps(r) + "\n")
                have.add((r["sid"], r["t"]))
                n += 1
    return n


def load_synop() -> list[dict]:
    if not SYNOP_FILE.exists():
        return []
    return [json.loads(l) for l in SYNOP_FILE.read_text().splitlines()]


def netatmo_sites() -> dict:
    """Son iki günün Netatmo dosyalarındaki yağış istasyonları → {"na:<sid>": (sid, lat, lon)}."""
    sites = {}
    for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl"))[-2:]:
        for line in p.read_text().splitlines():
            r = json.loads(line)
            sites[f"na:{r['sid']}"] = (r["sid"], r["lat"], r["lon"])
    return sites


def aws_sites() -> dict:
    p = DATA_DIR / "aws" / "stations.json"
    if not p.exists():
        return {}
    return {f"aws:{s['station_name']}": (s["station_name"], s["station_latitude"], s["station_longitude"])
            for s in json.loads(p.read_text())}


def all_sites() -> dict:
    """Doğrulama noktaları: {site_id: (ad, lat, lon)}."""
    s = {"girne": ("Girne merkez", *GIRNE)}
    s.update({f"synop:{k}": v for k, v in SYNOP_STATIONS.items()})
    s.update(netatmo_sites())
    s.update(aws_sites())
    return s


def log_forecasts(meta: dict, ens: np.ndarray, obs: np.ndarray, now_rain: np.ndarray, now_obs: np.ndarray,
                  rn: np.ndarray | None) -> int:
    """Ürün anında her doğrulama noktasının P serisini günlüğe yaz (öncü 0..60 dk, 5 dk adım, t0'a göre).
    ens/obs/now/rn kırpılmış ürün dizileri (run.py ile aynı)."""
    from cynowcast.composite.grid import GRID
    from cynowcast.point.events import point_series

    lead = np.array(meta["lead_min"], float)
    i0, j0 = meta["grid"]["crop_i0"], meta["grid"]["crop_j0"]
    ny, nx = now_rain.shape
    t0 = datetime.fromisoformat(meta["t0"])
    cal = 10 ** (float(meta.get("calibration_offset_db", 0.0)) / 16.0)
    VDIR.joinpath("fc").mkdir(parents=True, exist_ok=True)
    rows = []
    for site, (name, lat, lon) in all_sites().items():
        gi, gj = GRID.index(lat, lon)
        i, j = gi - i0, gj - j0
        if not (0 <= i < ny and 0 <= j < nx):
            continue
        s = point_series(ens, obs, lead, now_rain, now_obs, i, j, thr=float(meta["p_thr_mm_h"]), rn=rn)
        k = np.arange(0, 61, 5)
        rows.append({"t0": meta["t0"], "site": site, "lat": lat, "lon": lon,
                     "P": np.round(s.p_rain[k], 3).tolist(), "q50": np.round(s.r_p50[k], 2).tolist(),
                     "obs": np.round(s.observed[k], 2).tolist(), "blend": meta.get("blend"),
                     "obs_raw": None if np.isnan(now_rain[i, j]) or not now_obs[i, j] else round(float(now_rain[i, j]) / cal, 3)})
    with open(VDIR / "fc" / f"{t0:%Y%m%d}.jsonl", "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return len(rows)


def main(argv: list[str]) -> None:
    mode = argv[0] if argv else "loop"
    if mode == "fetch":
        b, e = (datetime.fromisoformat(x).replace(tzinfo=timezone.utc) for x in argv[1:3])
        print("yeni", store_synop(fetch_synop(b, e)))
        return
    while True:
        now = datetime.now(timezone.utc)
        try:
            n = store_synop(fetch_synop(now - timedelta(hours=6), now))
            print(f"{now:%Y-%m-%d %H:%M} synop yeni {n}", flush=True)
            from cynowcast.verify.report import write_report
            write_report()
            from cynowcast.calibration_regional import update as reg_update
            rd = reg_update()["regions"]
            print(f"{now:%Y-%m-%d %H:%M} bölgesel kalibrasyon: kuzey n={rd['north']['n']} "
                  f"ofset={rd['north']['offset_db']} (ağırlık {rd['north']['weight']})", flush=True)
        except Exception as err:  # noqa: BLE001
            print(f"{now:%Y-%m-%d %H:%M} HATA {type(err).__name__}: {err}", flush=True)
        time.sleep(1800)


if __name__ == "__main__":
    main(sys.argv[1:])
