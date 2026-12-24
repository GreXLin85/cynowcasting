"""EUMETSAT Data Store: MTG (Meteosat-12) ürünlerini radar ızgarasına kırp (EXP-011).

Ürünler (10 dk, 0° tam disk; gecikmeler 2026-12-12 ölçümü):
- clm : FCI L2 Cloud Mask (EO:EUM:DAT:0678), ~16 dk gecikme, 4–7 MB/dosya
- li  : LI Accumulated Flashes (EO:EUM:DAT:0686), ~6 dk gecikme, ~1–3 MB/dosya

Kimlik: ~/.config/cynowcast/eumetsat.env (EUMETSAT_CONSUMER_KEY/SECRET; proje dışında, 600).
Çıktı: DATA_DIR/eumetsat/<ürün>/<YYYYmmddHHMM>.npz — ızgara (512×512) üzerinde en-yakın örnekleme.
  clm: cloud_state uint8 (ham MTG kodları)
  li : flashes float32 (10 dk toplam yıldırım/piksel, FCI 2 km pikseli başına)

Kullanım:
  uv run python -m cynowcast.ingest.eumetsat backfill 2026-12-09T23:50 2026-12-12T19:00
  uv run python -m cynowcast.ingest.eumetsat latest
  uv run python -m cynowcast.ingest.eumetsat loop     # systemd: cynowcast-eumetsat (5 dk'da bir)
"""
from __future__ import annotations

import logging
import os
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import h5py
import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR

log = logging.getLogger("eumetsat")
OUT = DATA_DIR / "eumetsat"
ENV = Path.home() / ".config/cynowcast/eumetsat.env"
PRODUCTS = {
    "clm": ("EO:EUM:DAT:0678", lambda e: e.endswith(".nc")),
    "li": ("EO:EUM:DAT:0686", lambda e: "BODY" in e and e.endswith(".nc")),
}
H = 35786400.0


def _creds() -> tuple[str, str]:
    env = dict(os.environ)
    if ENV.exists():
        for line in ENV.read_text().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip())
    return env["EUMETSAT_CONSUMER_KEY"], env["EUMETSAT_CONSUMER_SECRET"]


@lru_cache(maxsize=1)
def _store():
    import eumdac
    return eumdac.DataStore(eumdac.AccessToken(_creds()))


@lru_cache(maxsize=1)
def geos_index() -> tuple[np.ndarray, np.ndarray]:
    """Izgara piksel merkezleri → MTG 2 km satır/sütun (0 tabanlı, ham dosya dizisi indeksleri)."""
    from pyproj import Proj
    lon, lat = GRID.lonlat
    p = Proj(proj="geos", h=H, lon_0=0.0, sweep="y", ellps="WGS84")
    x, y = p(lon, lat)
    xr, yr = np.asarray(x) / H, np.asarray(y) / H
    # x: add_offset 0.15561952, scale −5.5887776e-05; y: −0.15561952, +5.5887776e-05; değerler 1..5568
    col = np.rint((xr - 0.15561952) / -5.5887776e-05).astype(int) - 1
    row = np.rint((yr + 0.15561952) / 5.5887776e-05).astype(int) - 1
    return row, col


def _crop_clm(path: Path) -> np.ndarray:
    row, col = geos_index()
    with h5py.File(path) as h:
        r0, r1, c0, c1 = row.min(), row.max() + 1, col.min(), col.max() + 1
        sub = h["cloud_state"][r0:r1, c0:c1]
    return sub[row - r0, col - c0].astype(np.uint8)


def _crop_li(path: Path) -> np.ndarray:
    row, col = geos_index()
    r0, r1, c0, c1 = row.min(), row.max() + 1, col.min(), col.max() + 1
    dense = np.zeros((r1 - r0, c1 - c0), np.float32)
    with h5py.File(path) as h:
        xs, ys = h["x"][:].astype(int) - 1, h["y"][:].astype(int) - 1   # sütun, satır
        acc = h["flash_accumulation"][:].astype(np.float32) * 0.001
        fill = h["flash_accumulation"][:] == 65535
    m = (~fill) & (ys >= r0) & (ys < r1) & (xs >= c0) & (xs < c1)
    np.add.at(dense, (ys[m] - r0, xs[m] - c0), acc[m])
    return dense[row - r0, col - c0]


def fetch(kind: str, t: datetime, overwrite: bool = False) -> Path | None:
    """t (10 dk sınırı, UTC naive) için ürünü indir, kırp, kaydet."""
    dst = OUT / kind / f"{t:%Y%m%d%H%M}.npz"
    if dst.exists() and not overwrite:
        return dst
    cid, pick = PRODUCTS[kind]
    res = _store().get_collection(cid).search(dtstart=t + timedelta(minutes=1), dtend=t + timedelta(minutes=9))
    prods = [p for p in res if p.sensing_start <= t + timedelta(minutes=1) and p.sensing_end >= t + timedelta(minutes=9)]
    if not prods:
        return None
    p = prods[0]
    entry = next(e for e in p.entries if pick(e))
    with tempfile.TemporaryDirectory(dir=OUT) as td:
        f = Path(td) / "x.nc"
        with p.open(entry=entry) as r, open(f, "wb") as o:
            shutil.copyfileobj(r, o)
        arr = _crop_clm(f) if kind == "clm" else _crop_li(f)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if kind == "clm":
        np.savez_compressed(dst, cloud_state=arr, sensing_start=str(p.sensing_start))
    else:
        np.savez_compressed(dst, flashes=arr.astype(np.float32), sensing_start=str(p.sensing_start))
    return dst


def backfill(t0: datetime, t1: datetime, kinds=("clm", "li"), workers: int = 4) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ts = []
    t = t0.replace(minute=t0.minute - t0.minute % 10, second=0, microsecond=0)
    while t <= t1:
        ts.append(t)
        t += timedelta(minutes=10)
    jobs = [(k, t) for t in ts for k in kinds]

    def one(job):
        try:
            return job, fetch(*job)
        except Exception as e:  # noqa: BLE001
            return job, e
    with ThreadPoolExecutor(workers) as ex:
        for n, ((k, t), r) in enumerate(ex.map(one, jobs)):
            if isinstance(r, Exception) or r is None:
                log.warning("%s %s: %s", k, t, r)
            if n % 50 == 0:
                log.info("%d/%d", n, len(jobs))


def latest(kinds=("clm", "li")) -> None:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    for k in kinds:
        for back in range(1, 5):
            t = (now - timedelta(minutes=10 * back)).replace(second=0, microsecond=0)
            t = t.replace(minute=t.minute - t.minute % 10)
            try:
                if fetch(k, t):
                    break
            except Exception as e:  # noqa: BLE001
                log.warning("%s %s: %s", k, t, e)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if sys.argv[1] == "backfill":
        backfill(datetime.fromisoformat(sys.argv[2]), datetime.fromisoformat(sys.argv[3]))
    elif sys.argv[1] == "loop":
        import time
        while True:
            try:
                latest()
                # kaçırılanları doldur (son 2 saat; var olanlar atlanır)
                now = datetime.now(timezone.utc).replace(tzinfo=None)
                backfill(now - timedelta(hours=2), now - timedelta(minutes=30), workers=2)
            except Exception as e:  # noqa: BLE001
                log.warning("döngü hatası: %s", e)
            time.sleep(300)
    else:
        latest()
