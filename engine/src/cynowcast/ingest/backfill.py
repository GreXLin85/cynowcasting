"""WIS2 küresel önbelleğinden (NOAA S3) geçmiş hacimleri geri doldur.

NOAA kovası ~61 saat tutuyor (garanti 24 saat). Dosyalar agromet ile aynı.
Çalıştırma: uv run python -m cynowcast.ingest.backfill [--workers 3]
"""
from __future__ import annotations

import argparse
import logging
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import requests

from cynowcast.config import DATA_DIR
from cynowcast.ingest import collector
from cynowcast.ingest.gamic import parse_name

S3 = "https://wis2globalcache.s3.amazonaws.com"
PREFIX = "data/cy-dom/data/core/weather/experimental/surface-based-observations/radar/"
NS = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
log = logging.getLogger("backfill")


def list_s3() -> list[str]:
    keys, token = [], None
    while True:
        params = {"list-type": "2", "prefix": PREFIX}
        if token:
            params["continuation-token"] = token
        r = requests.get(S3, params=params, timeout=60)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        keys += [c.find("s:Key", NS).text for c in root.findall("s:Contents", NS)]
        if root.findtext("s:IsTruncated", namespaces=NS) == "true":
            token = root.findtext("s:NextContinuationToken", namespaces=NS)
        else:
            return keys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout),
                                  logging.FileHandler(DATA_DIR / "logs" / "backfill.log")])
    keys = [k for k in list_s3() if re.search(r"LONGRANGE_(LCA|PFO)_\d{14}_\d{2}\.h5$", k)]
    have = {p.name for p in (DATA_DIR / "reduced").glob("*.h5")}
    todo = [k for k in keys if k.rsplit("/", 1)[1] not in have]
    log.info("S3: %d dosya, eksik: %d", len(keys), len(todo))

    def job(key: str):
        name = key.rsplit("/", 1)[1]
        radar, ts = parse_name(name)
        try:
            rec = collector.process(name, radar, ts, url=f"{S3}/{key}")
            log.info("ok %s rain=%.4f", name, rec["rain_frac_20dbz"])
        except Exception as e:
            log.warning("hata %s: %s", name, e)

    # yeni → eski: en değerli (yakın) veri önce
    with ThreadPoolExecutor(args.workers) as ex:
        list(ex.map(job, sorted(todo, reverse=True)))
    collector.ensure_free_space()


if __name__ == "__main__":
    main()
