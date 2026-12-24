"""GAMIC HDF5 hacmini küçült: düşük elevasyonlar + gerekli momentler, gzip.

Çıktı yine geçerli bir GAMIC dosyasıdır (xradar engine="gamic" ile okunur).
"""
from __future__ import annotations

import h5py

KEEP_MOMENTS = {"Zh", "UZh", "ZDR", "KDP", "PHIDP", "SNRh", "Vh"}
KEEP_SCANS = 32  # tüm taramalar (LCA/PFO: 8; 0.5°–18°). Motor yalnızca scan0..4 okur; üsttekiler VPR/3B için (2026-12-13)


def _copy_attrs(src, dst):
    for k, v in src.attrs.items():
        dst.attrs[k] = v


def _mname(obj) -> str:
    m = obj.attrs.get("moment")
    return m.decode() if isinstance(m, bytes) else str(m)


def reduce_gamic(src_path: str, dst_path: str, n_scans: int = KEEP_SCANS,
                 moments: set[str] = KEEP_MOMENTS, level: int = 4) -> None:
    with h5py.File(src_path, "r") as fi, h5py.File(dst_path, "w") as fo:
        _copy_attrs(fi, fo)
        for g in ("what", "where", "how"):
            if g in fi:
                fi.copy(g, fo)
        for i in range(n_scans):
            name = f"scan{i}"
            if name not in fi:
                break
            si, so = fi[name], fo.create_group(name)
            _copy_attrs(si, so)
            zh_mask = None
            for k in si:
                if k.startswith("moment_") and _mname(si[k]) == "Zh":
                    zh_mask = si[k][()] == 0  # 0 = undetect/nodata (GAMIC)
            for k in si:
                obj = si[k]
                if k.startswith("moment_"):
                    m = _mname(obj)
                    if m not in moments:
                        continue
                    arr = obj[()]
                    # Zh boşsa diğer momentler bilgi taşımaz -> sıfırla (gzip ~10x).
                    # UZh scan0'da maskesiz kalır: clutter filtresi kıyası için.
                    if zh_mask is not None and m != "Zh" and not (m == "UZh" and i == 0):
                        arr = arr.copy()
                        arr[zh_mask] = 0
                    d = so.create_dataset(k, data=arr, compression="gzip",
                                          compression_opts=level, shuffle=True,
                                          chunks=True)
                    _copy_attrs(obj, d)
                else:
                    si.copy(k, so)
