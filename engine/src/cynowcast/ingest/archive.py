"""Ham GAMIC arşivini (data/keep) kayıpsız yeniden sıkıştır: gzip-6 → Zstandard.

Dosya yine aynı adlı, aynı yapılı bir HDF5'tir; yalnızca moment veri setlerinin
sıkıştırma filtresi değişir. Okumak için `import hdf5plugin` yeterli
(cynowcast.ingest paketi bunu kendisi yapar).

Güvenlik: yeni dosya geçici adla yazılır, her veri setinin baytları, her
özniteliğin tipi/değeri ve ağaç yapısı orijinalle birebir karşılaştırılır;
yalnızca hepsi aynıysa orijinalin yerine konur (os.replace, atomik).
Kazanç ~%7–8 (EXP ölçümü: gürültü kayıpsız sıkışmıyor).

Kullanım:
    python -m cynowcast.ingest.archive            # sıkıştırılmamış tüm keep dosyaları
    python -m cynowcast.ingest.archive --jobs 2 --limit 10
"""
from __future__ import annotations

import argparse
import fcntl
import logging
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import h5py
import hdf5plugin
import numpy as np

from cynowcast.config import DATA_DIR

KEEP = DATA_DIR / "keep"
ZSTD_ID = 32015  # HDF5 kayıtlı filtre kimliği (Zstandard)
LEVEL = 19

log = logging.getLogger("archive")


def is_zstd(path: Path) -> bool:
    with h5py.File(path, "r") as f:
        ds = f["scan0"]
        for k in ds:
            if k.startswith("moment_"):
                plist = ds[k].id.get_create_plist()
                return any(plist.get_filter(i)[0] == ZSTD_ID for i in range(plist.get_nfilters()))
    return False


def _copy_attrs(src, dst) -> None:
    for k in src.attrs:
        aid = src.attrs.get_id(k)
        dst.attrs.create(k, src.attrs[k], shape=aid.shape, dtype=aid.dtype)


def repack(src: Path, dst: Path, level: int = LEVEL) -> None:
    with h5py.File(src, "r") as fi, h5py.File(dst, "w") as fo:
        _copy_attrs(fi, fo)
        for name in fi:
            obj = fi[name]
            if not name.startswith("scan"):
                fi.copy(name, fo)  # what/where/how: aynen
                continue
            go = fo.create_group(name)
            _copy_attrs(obj, go)
            for k in obj:
                o = obj[k]
                if k.startswith("moment_"):
                    d = go.create_dataset(k, data=o[()], chunks=o.shape,
                                          **hdf5plugin.Zstd(clevel=level))
                    _copy_attrs(o, d)
                else:
                    obj.copy(k, go)  # ray_header vb. küçük: aynen


def _attrs_equal(a, b) -> bool:
    if set(a.attrs) != set(b.attrs):
        return False
    for k in a.attrs:
        ia, ib = a.attrs.get_id(k), b.attrs.get_id(k)
        if ia.dtype != ib.dtype or ia.shape != ib.shape:
            return False
        va, vb = np.asarray(a.attrs[k]), np.asarray(b.attrs[k])
        if va.tobytes() != vb.tobytes():
            return False
    return True


def identical(a: Path, b: Path) -> list[str]:
    """Farklılıkların listesi; boşsa iki dosya içerik olarak birebir aynı."""
    bad: list[str] = []
    with h5py.File(a, "r") as x, h5py.File(b, "r") as y:
        na: list[str] = []
        nb: list[str] = []
        x.visit(na.append)
        y.visit(nb.append)
        if sorted(na) != sorted(nb):
            return ["ağaç yapısı"]
        if not _attrs_equal(x, y):
            bad.append("/@attrs")
        for n in na:
            oa, ob = x[n], y[n]
            if type(oa) is not type(ob):
                bad.append(n + " tür")
                continue
            if not _attrs_equal(oa, ob):
                bad.append(n + "@attrs")
            if isinstance(oa, h5py.Dataset):
                if oa.dtype != ob.dtype or oa.shape != ob.shape or oa[()].tobytes() != ob[()].tobytes():
                    bad.append(n)
    return bad


def compress_one(path: str) -> tuple[str, int, int, str]:
    p = Path(path)
    if is_zstd(p):
        return p.name, 0, 0, "zaten"
    tmp = p.with_name(p.name + ".zst.tmp")
    before = p.stat().st_size
    st = p.stat()
    try:
        repack(p, tmp)
        bad = identical(p, tmp)
        if bad:
            tmp.unlink()
            return p.name, before, before, "FARKLI: " + ", ".join(bad[:3])
        after = tmp.stat().st_size
        if after >= before:
            tmp.unlink()
            return p.name, before, before, "kazanç yok"
        os.utime(tmp, ns=(st.st_atime_ns, st.st_mtime_ns))
        os.replace(tmp, p)
        return p.name, before, after, "ok"
    except Exception as e:  # noqa: BLE001
        if tmp.exists():
            tmp.unlink()
        return p.name, before, before, f"HATA: {e}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-age", type=int, default=600, help="saniye; yeni taşınan dosyaya dokunma")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    lock = open(KEEP / ".archive.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log.info("başka bir sıkıştırma çalışıyor; çıkılıyor")
        return
    for t in KEEP.glob("*.zst.tmp"):  # yarıda kalmış eski deneme
        t.unlink()
    now = time.time()
    files = sorted(str(f) for f in KEEP.glob("*.h5") if now - f.stat().st_mtime > args.min_age)
    if args.limit:
        files = files[: args.limit]
    tot_b = tot_a = n_ok = 0
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        for name, b, a, status in ex.map(compress_one, files):
            if status == "zaten":
                continue
            tot_b += b
            tot_a += a
            n_ok += status == "ok"
            log.info("%s %s %.1f→%.1f MB", status, name, b / 1e6, a / 1e6)
    if tot_b:
        log.info("bitti: %d dosya, %.2f→%.2f GB (%%%.1f kazanç), %.0f s",
                 n_ok, tot_b / 1e9, tot_a / 1e9, 100 * (1 - tot_a / tot_b), time.time() - t0)
    else:
        log.info("sıkıştırılacak dosya yok")


if __name__ == "__main__":
    main()
