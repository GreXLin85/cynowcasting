"""Nokta çevresinde son yıldırımlar — MTG LI Accumulated Flashes (ingest/eumetsat.py, 10 dk dilimler).

Gecikme: dilim sonu + ~6 dk → bilgi ~6–16 dk eski. Kış fırtınalarında LI algılama verimi düşük olabilir:
"şimşek yok" ≠ "fırtına yok" (yalnızca varlık bilgisi kullanılır).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR

LI_DIR = DATA_DIR / "eumetsat" / "li"
_yy, _xx = np.mgrid[:GRID.n, :GRID.n]


def near(lat: float, lon: float, now: datetime | None = None, window_min: int = 30, radius_km: float = 60.0) -> dict | None:
    """Son window_min dk'daki dilimlerde radius_km içinde çakış sayısı ve en yakın mesafe.
    Dilim dosyası yoksa None (veri yok — bilinmiyor)."""
    now = now or datetime.now(timezone.utc)
    t_min = (now - timedelta(minutes=window_min + 10)).strftime("%Y%m%d%H%M")
    t_max = now.strftime("%Y%m%d%H%M")
    files = [p for p in sorted(LI_DIR.glob("*.npz")) if t_min <= p.stem <= t_max]
    if not files:
        return None
    gi, gj = GRID.index(lat, lon)
    d = np.hypot(_yy - gi, _xx - gj) * GRID.res / 1000
    m = d <= radius_km
    total, nearest = 0.0, None
    for p in files:
        f = np.load(p)["flashes"]
        hit = (f > 0) & m
        if hit.any():
            total += float(f[hit].sum())
            dn = float(d[hit].min())
            nearest = dn if nearest is None else min(nearest, dn)
    last = datetime.strptime(files[-1].stem, "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
    return {"flashes": round(total, 1), "nearest_km": None if nearest is None else round(nearest),
            "window_min": window_min, "latest_slot": last.isoformat()}
