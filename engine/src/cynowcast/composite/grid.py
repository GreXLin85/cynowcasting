"""Ortak kartezyen ızgara: UTM 36N (EPSG:32636), 1 km, 512x512.

Kıbrıs 32–34.6°E aralığında; UTM36N merkez meridyeni 33°E olduğundan
bozulma ihmal edilebilir. 512 = 2^9 → pysteps FFT kaskadı için uygun.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np
from pyproj import Transformer

CRS = "EPSG:32636"
_to_xy = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)
_to_ll = Transformer.from_crs(CRS, "EPSG:4326", always_xy=True)


@dataclass(frozen=True)
class Grid:
    center_lat: float = 35.0
    center_lon: float = 33.2
    n: int = 512
    res: float = 1000.0  # m

    @cached_property
    def origin(self) -> tuple[float, float]:
        """Sol-üst köşe (x0, y0) — satır 0 kuzeyde."""
        cx, cy = _to_xy.transform(self.center_lon, self.center_lat)
        half = self.n * self.res / 2
        return cx - half, cy + half

    @cached_property
    def xy(self) -> tuple[np.ndarray, np.ndarray]:
        x0, y0 = self.origin
        xs = x0 + (np.arange(self.n) + 0.5) * self.res
        ys = y0 - (np.arange(self.n) + 0.5) * self.res
        return np.meshgrid(xs, ys)

    @cached_property
    def lonlat(self) -> tuple[np.ndarray, np.ndarray]:
        x, y = self.xy
        return _to_ll.transform(x, y)

    def index(self, lat: float, lon: float) -> tuple[int, int]:
        """(satır, sütun) piksel indeksi."""
        x, y = _to_xy.transform(lon, lat)
        x0, y0 = self.origin
        return int((y0 - y) // self.res), int((x - x0) // self.res)

    @cached_property
    def bounds_lonlat(self) -> list[list[float]]:
        """MapLibre image source köşeleri: [sol-üst, sağ-üst, sağ-alt, sol-alt]."""
        x0, y0 = self.origin
        x1, y1 = x0 + self.n * self.res, y0 - self.n * self.res
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        return [list(_to_ll.transform(x, y)) for x, y in pts]


GRID = Grid()
