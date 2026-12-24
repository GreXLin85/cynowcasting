"""Hızlı GAMIC HDF5 okuyucu (h5py). xradar ile doğrulandı (EXP-001).

Kod çözme: değer = dyn_min + (raw - 1) * (dyn_max - dyn_min) / (2^bits - 2),
raw == 0 → 'undetect' (eşik altı = kuru kabul). Menzil dışı ayrıca ele alınır.

DİKKAT: LCA dosyalarında scan/ray zaman damgaları yerel saat (UTC+2) olarak
'Z' etiketiyle yazılmış. Tek doğru zaman kaynağı dosya adı / kök /what/date.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import h5py
import numpy as np

NAME_RE = re.compile(r"LONGRANGE_(LCA|PFO)_(\d{14})_\d{2}\.h5$")


@dataclass
class Sweep:
    elevation: float
    azimuth: np.ndarray       # (nrays,) ray merkez azimutu, derece
    range_step: float         # m
    nbins: int
    moments: dict[str, np.ndarray]  # ad → (nrays, nbins) float32, NaN = undetect
    missing: np.ndarray | None = None  # (nrays,) True = ışın gözlem dışı (qc.interference)


@dataclass
class Volume:
    radar: str
    time: datetime
    lat: float
    lon: float
    alt: float
    sweeps: list[Sweep]


def parse_name(path: str | Path) -> tuple[str, datetime]:
    m = NAME_RE.search(str(path))
    if not m:
        raise ValueError(f"beklenmeyen dosya adı: {path}")
    return m.group(1), datetime.strptime(m.group(2), "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)


def _decode(ds) -> np.ndarray:
    raw = ds[()]
    a = ds.attrs
    lo, hi = float(a["dyn_range_min"]), float(a["dyn_range_max"])
    nmax = np.iinfo(raw.dtype).max
    out = lo + (raw.astype(np.float32) - 1.0) * (hi - lo) / (nmax - 1)
    out[raw == 0] = np.nan
    return out


def read_volume(path: str | Path, moments: tuple[str, ...] = ("Zh",), max_scans: int = 5) -> Volume:
    radar, t = parse_name(path)
    sweeps = []
    with h5py.File(path, "r") as f:
        w = {k: float(f["where"].attrs[k]) for k in ("lat", "lon", "height")}
        for i in range(max_scans):
            name = f"scan{i}"
            if name not in f:
                break
            s = f[name]
            how = s["how"].attrs
            rh = s["ray_header"][()]
            a0, a1 = rh["azimuth_start"], rh["azimuth_stop"]
            az = np.mod(a0 + np.mod(a1 - a0, 360.0) / 2.0, 360.0)
            order = np.argsort(az, kind="stable")  # tarama 0°'den başlamıyor
            az = az[order]
            mom = {}
            for k in s:
                if k.startswith("moment_"):
                    m = s[k].attrs["moment"]
                    m = m.decode() if isinstance(m, bytes) else str(m)
                    if m in moments:
                        mom[m] = _decode(s[k])[order]
            sweeps.append(Sweep(float(how["elevation"]), az.astype(np.float32),
                                float(how["range_step"]) * float(how.get("range_samples", 1)),
                                int(how["bin_count"]), mom))
    return Volume(radar, t, float(w["lat"]), float(w["lon"]), float(w["height"]), sweeps)
