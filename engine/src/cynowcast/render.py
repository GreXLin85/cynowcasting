"""Harita PNG'leri: renk körlüğüne uygun mavi rampa (research/ux/precip-color-palettes.md).

Kuru = şeffaf; gözlem yok = gri çapraz tarama (veri yok ≠ yağış yok). Düz gri kullanılmaz:
OpenFreeMap positron altlığında deniz de gri ve "radar görmüyor" ile karışıyordu.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

# (eşik mm/h, RGBA)
RAMP = [
    (0.1, (147, 197, 253, 200)),   # #93C5FD çisenti
    (0.5, (59, 130, 246, 215)),    # #3B82F6 hafif
    (2.5, (29, 78, 216, 230)),     # #1D4ED8 orta
    (7.6, (30, 58, 138, 240)),     # #1E3A8A kuvvetli
]
NODATA = (100, 100, 100, 120)       # tarama çizgisi
NODATA_BG = (120, 120, 120, 35)     # çizgi arası
HATCH_PX = 4                        # 1 km piksel → ~4 km aralıklı çapraz çizgiler


def colorize(rain: np.ndarray) -> np.ndarray:
    h, w = rain.shape
    out = np.zeros((h, w, 4), np.uint8)
    nod = np.isnan(rain)
    yy, xx = np.mgrid[:h, :w]
    line = ((yy + xx) % HATCH_PX) == 0
    out[nod & line] = NODATA
    out[nod & ~line] = NODATA_BG
    r = np.nan_to_num(rain, nan=-1)
    for thr, c in RAMP:
        out[r >= thr] = c
    return out


def write_png(path: Path, rain: np.ndarray) -> None:
    Image.fromarray(colorize(rain), "RGBA").save(path, optimize=True)
