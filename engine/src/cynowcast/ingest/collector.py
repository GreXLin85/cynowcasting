"""Agromet radar toplayıcı.

Agromet yalnızca son ~2.5 saati tuttuğu için sürekli çalışmalı.
Her döngüde sayfayı tarar, yeni .h5 dosyalarını indirir, küçültür (reduce.py),
ham dosyayı siler. Yağışlı taramaların ham hâlini saklar.

Saklama ilkesi (2026-12-13, kullanıcı kararı: "işimize yarayabilecek her şeyi tut, disk gerekirse büyütülür"):
  - küçültülmüş dosya: tüm taramalar (8 elevasyon), yaşa göre SİLİNMEZ
  - ham dosya: yağışlı her tarama (scan0'da >20 dBZ oranı > 0.006), yaşa göre SİLİNMEZ
  - yalnızca acil durum: diskte MIN_FREE_GB'tan az yer kalırsa önce en eski ham dosyalar,
    sonra en eski KURU küçültülmüş taramalar silinir; yağışlı küçültülmüş taramalara dokunulmaz.
    WARN_FREE_GB altında her döngüde uyarı loglanır (disk büyütme zamanı).

Çalıştırma:  uv run python -m cynowcast.ingest.collector [--once]
Durdurma:    kill $(cat data/collector.pid)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import h5py
import numpy as np
import requests

from cynowcast.config import DATA_DIR
from cynowcast.ingest.reduce import reduce_gamic

BASE = "https://agromet.dom.org.cy"
INDEX_URL = f"{BASE}/stations_data/radar"
FILE_RE = re.compile(r"/uploads/radars/(LONGRANGE_(LCA|PFO)_(\d{14})_\d{2}\.h5)")
UA = {"User-Agent": "cynowcast-research/0.1 (radar nowcasting R&D)"}

RAW = DATA_DIR / "raw"
REDUCED = DATA_DIR / "reduced"
KEEP = DATA_DIR / "keep"
MANIFEST = DATA_DIR / "manifest.jsonl"

MIN_FREE_GB = 5.0    # bunun altında acil silme (toplama durmasın diye)
WARN_FREE_GB = 10.0  # bunun altında uyarı: disk büyütülmeli
WET_FRAC = 0.006     # scan0 >20 dBZ oranı; üstü "yağışlı" (ham saklanır, acil silmede korunur)
POLL_SECONDS = 60

log = logging.getLogger("collector")


def list_remote() -> list[tuple[str, str, datetime]]:
    r = requests.get(INDEX_URL, headers=UA, timeout=30)
    r.raise_for_status()
    out = {}
    for m in FILE_RE.finditer(r.text):
        name, radar, ts = m.group(1), m.group(2), m.group(3)
        out[name] = (name, radar, datetime.strptime(ts, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc))
    return sorted(out.values(), key=lambda x: x[2])


def rain_fraction(path: Path, dbz_thr: float = 20.0) -> float:
    """scan0 Zh içinde > dbz_thr piksel oranı (kaba yağış göstergesi)."""
    with h5py.File(path, "r") as f:
        s = f["scan0"]
        for k in s:
            if k.startswith("moment_"):
                m = s[k].attrs.get("moment")
                m = m.decode() if isinstance(m, bytes) else m
                if m == "Zh":
                    raw = s[k][()]
                    a = s[k].attrs
                    lo, hi = float(a["dyn_range_min"]), float(a["dyn_range_max"])
                    nmax = 65535 if raw.dtype == np.uint16 else 255
                    dbz = lo + (raw.astype(np.float32) - 1) * (hi - lo) / (nmax - 1)
                    valid = raw > 0
                    return float(np.mean(valid & (dbz > dbz_thr)))
    return 0.0


def dir_size(p: Path) -> int:
    return sum(f.stat().st_size for f in p.glob("*.h5"))


def free_gb(p: Path) -> float:
    return shutil.disk_usage(p.resolve()).free / 1024**3


def _manifest_rain() -> dict:
    out = {}
    if MANIFEST.exists():
        for line in MANIFEST.read_text().splitlines():
            r = json.loads(line)
            out[r["name"]] = r.get("rain_frac_20dbz")
    return out


def ensure_free_space() -> None:
    """Acil durum koruması: yalnızca boş alan MIN_FREE_GB'ın altına inerse siler."""
    root = REDUCED if REDUCED.exists() else DATA_DIR
    free = free_gb(root)
    if free >= WARN_FREE_GB:
        return
    log.warning("DİSK: boş alan %.1f GB (< %.0f GB) — ek disk büyütülmeli", free, WARN_FREE_GB)
    if free >= MIN_FREE_GB:
        return
    by_time = lambda f: f.name[-21:]  # zaman damgası
    for f in sorted(KEEP.glob("*.h5"), key=by_time):
        if free_gb(root) >= MIN_FREE_GB:
            return
        f.unlink()
        log.warning("acil silme (ham): %s", f.name)
    rain = _manifest_rain()
    for f in sorted(REDUCED.glob("*.h5"), key=by_time):
        if free_gb(root) >= MIN_FREE_GB:
            return
        rf = rain.get(f.name)
        if rf is None:
            rf = rain_fraction(f)
        if rf <= WET_FRAC:
            f.unlink()
            log.warning("acil silme (kuru tarama): %s", f.name)
    if free_gb(root) < MIN_FREE_GB:
        log.error("DİSK DOLU: yalnızca yağışlı taramalar kaldı, silinmiyor — disk büyütülmeli")


def download(name: str, url: str | None = None) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    tmp = RAW / (name + ".part")
    with requests.get(url or f"{BASE}/uploads/radars/{name}", headers=UA, timeout=180, stream=True) as r:
        r.raise_for_status()
        with open(tmp, "wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)
    dst = RAW / name
    tmp.rename(dst)
    return dst


def process(name: str, radar: str, ts: datetime, url: str | None = None) -> dict:
    raw = download(name, url)
    sha = hashlib.sha256(raw.read_bytes()).hexdigest()[:16]
    REDUCED.mkdir(parents=True, exist_ok=True)
    red = REDUCED / name
    reduce_gamic(str(raw), str(red))
    rf = rain_fraction(red)
    kept = False
    if rf > WET_FRAC:  # anlamlı yankı varsa ham dosyayı sakla
        KEEP.mkdir(parents=True, exist_ok=True)
        shutil.move(raw, KEEP / name)
        kept = True
    else:
        raw.unlink()
    rec = {"name": name, "radar": radar, "time": ts.isoformat(), "sha16": sha,
           "raw_bytes": None, "reduced_bytes": red.stat().st_size,
           "rain_frac_20dbz": round(rf, 5), "kept_raw": kept,
           "fetched_at": datetime.now(timezone.utc).isoformat()}
    with open(MANIFEST, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


def run_once() -> int:
    have = {p.name for p in REDUCED.glob("*.h5")} if REDUCED.exists() else set()
    n = 0
    for name, radar, ts in list_remote():
        if name in have:
            continue
        try:
            rec = process(name, radar, ts)
            n += 1
            log.info("ok %s red=%.1fMB rain=%.4f kept=%s", name,
                     rec["reduced_bytes"] / 1e6, rec["rain_frac_20dbz"], rec["kept_raw"])
        except Exception as e:  # ağ/dosya hatası: bir sonraki döngüde tekrar denenir
            log.warning("hata %s: %s", name, e)
            for p in (RAW / name, RAW / (name + ".part")):
                if p.exists():
                    p.unlink()
    ensure_free_space()
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    args = ap.parse_args()
    (DATA_DIR / "logs").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout),
                                  logging.FileHandler(DATA_DIR / "logs" / "collector.log")])
    if args.once:
        run_once()
        return
    (DATA_DIR / "collector.pid").write_text(str(os.getpid()))
    from cynowcast.ingest import aws

    while True:
        try:
            run_once()
        except Exception as e:
            log.warning("döngü hatası: %s", e)
        try:
            if aws.poll():
                log.info("aws: yeni 10 dk pencere kaydedildi")
        except Exception as e:
            log.warning("aws hatası: %s", e)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
