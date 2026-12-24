import h5py
import numpy as np

from cynowcast.ingest import archive as ar


def _fake(path):
    rng = np.random.default_rng(0)
    with h5py.File(path, "w") as f:
        f.attrs["software"] = np.bytes_("GAMIC")
        f.create_group("what").attrs.create("date", np.bytes_("2026-12-16"))
        s = f.create_group("scan0")
        s.attrs["elevation"] = np.float64(0.5)
        for i, (dt, m) in enumerate([(np.uint16, "Zh"), (np.uint8, "PHIDP")]):
            a = rng.integers(0, 200, size=(36, 250)).astype(dt)
            d = s.create_dataset(f"moment_{i}", data=a, compression="gzip", compression_opts=6, chunks=a.shape)
            d.attrs.create("moment", np.bytes_(m))
            d.attrs["dyn_range_min"] = np.float32(-64)
        s.create_dataset("ray_header", data=np.zeros(36, dtype=[("azimuth_start", "<f8"), ("timestamp", "<i8")]))


def test_compress_is_lossless_and_idempotent(tmp_path):
    p = tmp_path / "LONGRANGE_PFO_20261216020257_00.h5"
    _fake(p)
    ref = tmp_path / "ref.h5"
    ref.write_bytes(p.read_bytes())
    mtime = p.stat().st_mtime_ns
    name, before, after, status = ar.compress_one(str(p))
    assert status in ("ok", "kazanç yok")
    if status == "ok":
        assert ar.is_zstd(p) and after < before
        assert p.stat().st_mtime_ns == mtime
    assert ar.identical(ref, p) == []
    assert ar.compress_one(str(p))[3] in ("zaten", "kazanç yok")
    assert not list(tmp_path.glob("*.tmp"))


def test_identical_detects_changed_value(tmp_path):
    a, b = tmp_path / "a.h5", tmp_path / "b.h5"
    _fake(a); _fake(b)
    with h5py.File(b, "r+") as f:
        d = f["scan0/moment_1"]
        x = d[()]; x[0, 0] ^= 1; d[...] = x
    assert ar.identical(a, b) == ["scan0/moment_1"]
