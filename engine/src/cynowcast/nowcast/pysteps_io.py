"""pysteps 2.x (xarray arayüzü) için yardımcılar."""
from __future__ import annotations

from datetime import datetime

import numpy as np
import xarray as xr
from pysteps.xarray_helpers import convert_input_to_xarray_dataset

from cynowcast.composite.grid import GRID

PROJ4 = "+proj=utm +zone=36 +datum=WGS84 +units=m +no_defs"
RAIN_THR = 0.1  # mm/h


def metadata(grid=GRID, shape: tuple[int, int] | None = None) -> dict:
    x0, y0 = grid.origin
    ny, nx = shape or (grid.n, grid.n)
    px = grid.n * grid.res / nx
    return {
        "unit": "mm/h", "accutime": 5.0, "transform": None,
        "threshold": RAIN_THR, "zerovalue": 0.0,
        "x1": x0, "x2": x0 + grid.n * grid.res,
        "y1": y0 - grid.n * grid.res, "y2": y0,
        "xpixelsize": px, "ypixelsize": grid.n * grid.res / ny,
        "yorigin": "upper", "projection": PROJ4,
        "institution": "cynowcast", "cartesian_unit": "m",
    }


def to_dataset(rain: np.ndarray, start: datetime, timestep_s: int) -> xr.Dataset:
    """rain: (T, ny, nx) mm/h. NaN → 0 (gözlem maskesi ayrıca taşınır)."""
    r = np.nan_to_num(rain, nan=0.0).astype(np.float64)
    ds = convert_input_to_xarray_dataset(r, None, metadata(shape=r.shape[-2:]), startdate=start, timestep=timestep_s)
    return ds


def db(ds: xr.Dataset) -> xr.Dataset:
    from pysteps.utils.transformation import dB_transform

    return dB_transform(ds, threshold=RAIN_THR, zerovalue=-15.0)


def precip(ds: xr.Dataset) -> np.ndarray:
    return ds[ds.attrs["precip_var"]].values
