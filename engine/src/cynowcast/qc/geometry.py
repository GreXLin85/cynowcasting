"""Radar ışın geometrisi, DEM örnekleme ve ışın engellemesi (Bech et al. 2003).

Her radar + elevasyon için ızgara pikseline düşen:
  - ışın merkez yüksekliği (m, deniz seviyesine göre)
  - kümülatif ışın engelleme oranı CBB (0 açık … 1 tam kapalı)
  - polar indeksler (ray, 1-km menzil kapısı)
hesaplanır ve data/cache altında saklanır.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from pyproj import Geod

from cynowcast.config import DATA_DIR, RADARS
from cynowcast.composite.grid import GRID, Grid

KE = 4.0 / 3.0
RE = 6_371_000.0
BEAMWIDTH_DEG = 1.0
ELEVATIONS = [0.5, 1.362, 2.219, 3.082, 4.021]  # scan0..scan4 (GAMIC)
NEAR_FIELD_M = 2000.0
GATE_M = 1000.0  # polar veriyi 1 km kapılarda ortalıyoruz (10 x 100 m)
_geod = Geod(ellps="WGS84")


def beam_height(r: np.ndarray, el_deg: float, alt: float) -> np.ndarray:
    """Doviak & Zrnić: h = sqrt(r² + (ke·Re)² + 2 r ke Re sinθ) − ke Re + h0."""
    th = np.deg2rad(el_deg)
    k = KE * RE
    return np.sqrt(r**2 + k**2 + 2 * r * k * np.sin(th)) - k + alt


def ground_range(r: np.ndarray, el_deg: float, alt: float) -> np.ndarray:
    th = np.deg2rad(el_deg)
    k = KE * RE
    h = beam_height(r, el_deg, alt) - alt
    return k * np.arcsin(r * np.cos(th) / (k + h))


def beam_block_frac(th: np.ndarray, bh: np.ndarray, a: np.ndarray) -> np.ndarray:
    """Bech et al. (2003) Eq. 2 — kısmi ışın engelleme (wradlib.qual ile aynı)."""
    y = th - bh
    ya = np.clip(y / a, -1, 1)
    pbb = (ya * np.sqrt(np.maximum(a**2 - y**2, 0)) + a * np.arcsin(ya) + np.pi * a / 2) / (np.pi * a)
    return np.clip(pbb, 0, 1)


class DEM:
    def __init__(self, folder: Path = DATA_DIR / "dem"):
        import rasterio
        from rasterio.merge import merge

        srcs = [rasterio.open(p) for p in sorted(folder.glob("*.tif"))]
        arr, tr = merge(srcs)
        self.z = np.nan_to_num(arr[0].astype(np.float32), nan=0.0)
        self.z[self.z < -100] = 0.0
        self.lon0, self.dlon, self.lat0, self.dlat = tr.c, tr.a, tr.f, tr.e
        for s in srcs:
            s.close()

    def sample(self, lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
        j = ((lon - self.lon0) / self.dlon).astype(int)
        i = ((lat - self.lat0) / self.dlat).astype(int)
        ok = (i >= 0) & (i < self.z.shape[0]) & (j >= 0) & (j < self.z.shape[1])
        out = np.zeros(lon.shape, np.float32)  # alan dışı = deniz
        out[ok] = self.z[i[ok], j[ok]]
        return out


def polar_cbb(radar: str, el: float, dem: DEM, n_rays: int = 360, step: float = 250.0) -> tuple[np.ndarray, np.ndarray]:
    """Polar (ray, menzil) üzerinde kümülatif engelleme. Dönüş: (r_m, cbb[ray, r])."""
    site = RADARS[radar]
    r = np.arange(step / 2, site["max_range_m"], step)
    az = (np.arange(n_rays) + 0.5) * 360.0 / n_rays
    s = ground_range(r, el, site["alt"])
    AZ, S = np.meshgrid(az, s, indexing="ij")
    lon, lat, _ = _geod.fwd(np.full(AZ.shape, site["lon"]), np.full(AZ.shape, site["lat"]), AZ, S)
    th = dem.sample(lon, lat)
    bh = np.broadcast_to(beam_height(r, el, site["alt"]), th.shape)
    a = r * np.tan(np.deg2rad(BEAMWIDTH_DEG / 2))
    # Yakın alan (<2 km): anten kulesi/bina; DEM 90 m çözünürlükte sahayı
    # anten yüksekliğinden yüksek gösterebilir → engelleme hesabından çıkar.
    th = np.where(r[None, :] < NEAR_FIELD_M, -1e4, th)
    pbb = beam_block_frac(th, bh, np.broadcast_to(a, th.shape))
    cbb = np.maximum.accumulate(pbb, axis=1)
    # Işın merkezi araziye çarptıysa sonrası tamamen kayıp
    cbb[np.maximum.accumulate(th >= bh, axis=1)] = 1.0
    return r, cbb


def radar_lookup(radar: str, grid: Grid = GRID, dem: DEM | None = None) -> dict[str, np.ndarray]:
    """Izgara pikseli → polar indeks + kalite alanları. Önbellekli."""
    cache = DATA_DIR / "cache" / f"lookup_{radar}_{grid.n}_{int(grid.res)}.npz"
    if cache.exists():
        return dict(np.load(cache))
    dem = dem or DEM()
    site = RADARS[radar]
    lon, lat = grid.lonlat
    az, _, dist = _geod.inv(np.full(lon.shape, site["lon"]), np.full(lat.shape, site["lat"]), lon, lat)
    az = np.mod(az, 360.0)
    out = {"az": az.astype(np.float32), "dist": dist.astype(np.float32)}
    for k, el in enumerate(ELEVATIONS):
        # yer mesafesi → eğik menzil (monoton tablo ile ters çevir)
        rr = np.arange(0, site["max_range_m"] + 2000, 100.0)
        r = np.interp(dist, ground_range(rr, el, site["alt"]), rr)
        h = beam_height(r, el, site["alt"])
        rp, cbb_p = polar_cbb(radar, el, dem)
        ri = np.clip(np.searchsorted(rp, r), 0, len(rp) - 1)
        ai = np.clip((az / (360.0 / cbb_p.shape[0])).astype(int), 0, cbb_p.shape[0] - 1)
        cbb = cbb_p[ai, ri]
        cbb[r > site["max_range_m"]] = 1.0
        out[f"r{k}"] = r.astype(np.float32)
        out[f"h{k}"] = h.astype(np.float32)
        out[f"cbb{k}"] = cbb.astype(np.float32)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, **out)
    return out
