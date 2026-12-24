"""Artık (residual) yer yankısı kontrolü.

GAMIC 'Zh' zaten Doppler clutter filtresinden geçmiş (UZh = filtresiz).
Kalan sabit yankılar (Trodos tepeleri, rüzgâr türbinleri, gemiler değil) için:
  1) static: arşivde pikselin >= FREQ_THR oranında > DBZ_THR eko verdiği
     yerler → o taramada NaN (bir üst taramaya düşer).  [ızgara uzayı]
  2) gabella: Gabella & Notarpietro (2002) doku filtresi (wradlib).  [polar]
  3) v2 dinamik harita (EXP-015): son günlerin taramalarından, tarama bazında ≥7 dBZ yankı sıklığı.
     Sahte = çok sık (≥0.6) VEYA sık (≥0.25) ama bir üst taramada belirgin seyrek (<0.4×).
     Gerçek yağış üst üste taramalarda birlikte görünür; deniz/yer yankısı yalnızca alçak taramada.
     Baf'ın batısındaki deniz yankısı (0.5°, 7–15 dBZ, Doppler filtresinden geçen) böyle yakalanır.
"""
from __future__ import annotations

import numpy as np

from cynowcast.config import DATA_DIR

DBZ_THR = 15.0
FREQ_THR = 0.5
MAP_PATH = DATA_DIR / "cache" / "static_clutter.npz"
MAP_V2_PATH = DATA_DIR / "cache" / "clutter_v2.npz"
V2_DBZ, V2_HI, V2_LO, V2_UP_RATIO, V2_DILATE = 7.0, 0.6, 0.25, 0.4, 2
V2_UP_MAX_H = 3000.0  # m; üst tarama bundan yüksekse "üstte yok" yağışın üstünden geçmek olabilir → kural 2 uygulanmaz
_cache: dict | None = None
_cache_v2: dict | None = None


def build_static_map(volume_paths_by_radar: dict, max_files: int = 400) -> dict:
    """Her radar/tarama için eko frekansı haritası (ızgara)."""
    from cynowcast.ingest.gamic import read_volume
    from cynowcast.composite.merge import to_grid

    out = {}
    for radar, items in volume_paths_by_radar.items():
        acc = None
        n = 0
        for _, p in items[-max_files:]:
            g = to_grid(read_volume(p))
            hit = np.nan_to_num(g.dbz, nan=-99) > DBZ_THR
            acc = hit.astype(np.float32) if acc is None else acc + hit
            n += 1
        if n:
            out[f"{radar}_freq"] = acc / n
            out[f"{radar}_n"] = np.array(n)
    MAP_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(MAP_PATH, **out)
    global _cache
    _cache = None
    return out


def build_map_v2(days: float = 7.0, step: int = 4, now=None) -> dict:
    """v2 dinamik yankı haritası (bkz. modül notu). ~4. her hacim, son `days` gün."""
    from datetime import datetime, timedelta, timezone
    from scipy.ndimage import binary_dilation
    from cynowcast.composite.merge import to_grid
    from cynowcast.composite.series import list_volumes
    from cynowcast.ingest.gamic import read_volume

    now = now or datetime.now(timezone.utc)
    out = {}
    for radar, items in list_volumes().items():
        items = [x for x in items if x[0] >= now - timedelta(days=days)][::step]
        acc = obs = h = None
        for _, p in items:
            g = to_grid(read_volume(p, ("Zh",)))
            z, h = g.dbz, g.h
            e = (np.nan_to_num(z, nan=-99) >= V2_DBZ).astype(np.float32)
            o = (~np.isnan(z)).astype(np.float32)
            acc = e if acc is None else acc + e
            obs = o if obs is None else obs + o
        if acc is None:
            continue
        f = acc / np.maximum(obs, 1)
        m = np.zeros(f.shape, bool)
        for k in range(f.shape[0]):
            if k + 1 < f.shape[0]:
                up, low_up = f[k + 1], np.nan_to_num(h[k + 1], nan=1e9) < V2_UP_MAX_H
            else:
                up, low_up = np.zeros_like(f[k]), np.zeros(f[k].shape, bool)
            mk = (f[k] >= V2_HI) | ((f[k] >= V2_LO) & (up < V2_UP_RATIO * f[k]) & low_up)
            m[k] = binary_dilation(mk, iterations=V2_DILATE)
        out[f"{radar}_mask"], out[f"{radar}_freq"], out[f"{radar}_n"] = m, f.astype(np.float16), np.array(len(items))
    out["built_at"] = np.array(now.isoformat())
    MAP_V2_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = MAP_V2_PATH.with_name(MAP_V2_PATH.stem + ".tmp.npz")
    np.savez_compressed(tmp, **out)
    tmp.replace(MAP_V2_PATH)
    global _cache_v2
    _cache_v2 = None
    return out


def mask_v2(radar: str) -> np.ndarray | None:
    global _cache_v2
    if _cache_v2 is None:
        _cache_v2 = dict(np.load(MAP_V2_PATH)) if MAP_V2_PATH.exists() else {}
    return _cache_v2.get(f"{radar}_mask")


def apply_clutter_v2(g) -> None:
    m = mask_v2(g.radar)
    if m is None:
        return apply_static_clutter(g)
    k = min(m.shape[0], g.dbz.shape[0])
    g.dbz[:k][m[:k]] = np.nan


def remove_speckle(z: np.ndarray, dry: float, thr: float = 7.0, max_px: int = 3, max_dbz: float = 20.0) -> int:
    """Kompozitte zayıf (tepe < max_dbz) ve küçük (≤ max_px, 8-komşu) yankı adacıklarını kuru yap. Dönüş: silinen piksel."""
    from scipy.ndimage import label, maximum, sum as nsum
    e = np.nan_to_num(z, nan=-99) >= thr
    lab, n = label(e, structure=np.ones((3, 3)))
    if n == 0:
        return 0
    idx = np.arange(1, n + 1)
    size = nsum(e, lab, idx)
    peak = maximum(np.nan_to_num(z, nan=-99), lab, idx)
    bad = np.zeros(n + 1, bool)
    bad[1:] = (size <= max_px) & (peak < max_dbz)
    kill = bad[lab]
    z[kill] = dry
    return int(kill.sum())


def static_mask(radar: str) -> np.ndarray | None:
    global _cache
    if _cache is None:
        _cache = dict(np.load(MAP_PATH)) if MAP_PATH.exists() else {}
    f = _cache.get(f"{radar}_freq")
    return None if f is None else f >= FREQ_THR


def apply_static_clutter(g) -> None:
    m = static_mask(g.radar)
    if m is None:
        return
    k = min(m.shape[0], g.dbz.shape[0])
    g.dbz[:k][m[:k]] = np.nan


def gabella_mask(dbz_polar: np.ndarray) -> np.ndarray:
    import wradlib as wrl

    z = np.nan_to_num(dbz_polar, nan=-32.0)
    return wrl.classify.filter_gabella(z, wsize=5, thrsnorain=0.0, tr1=6.0, n_p=8, tr2=1.3)


if __name__ == "__main__":  # python -m cynowcast.qc.clutter build  (günlük zamanlayıcı: cynowcast-clutter.timer)
    import sys
    if sys.argv[1:2] == ["build"]:
        o = build_map_v2()
        print("clutter v2:", {k: int(v.sum()) for k, v in o.items() if k.endswith("_mask")}, flush=True)
