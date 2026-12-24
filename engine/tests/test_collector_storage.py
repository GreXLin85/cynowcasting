import json

from cynowcast.ingest import collector as c


def _touch(p, name, n=10):
    f = p / name
    f.write_bytes(b"x" * n)
    return f


def test_emergency_eviction_spares_wet_reduced(tmp_path, monkeypatch):
    red, keep = tmp_path / "reduced", tmp_path / "keep"
    red.mkdir(); keep.mkdir()
    man = tmp_path / "manifest.jsonl"
    names = [f"LONGRANGE_LCA_2026121{d}000000_00.h5" for d in range(3)]
    _touch(keep, names[0]); wet = _touch(red, names[1]); dry = _touch(red, names[2])
    man.write_text("\n".join(json.dumps({"name": n, "rain_frac_20dbz": f}) for n, f in
                             [(names[1], 0.05), (names[2], 0.0)]) + "\n")
    monkeypatch.setattr(c, "REDUCED", red); monkeypatch.setattr(c, "KEEP", keep); monkeypatch.setattr(c, "MANIFEST", man)
    monkeypatch.setattr(c, "free_gb", lambda p: 1.0)  # disk hep dolu
    c.ensure_free_space()
    assert not (keep / names[0]).exists()   # önce ham
    assert not dry.exists()                  # sonra kuru küçültülmüş
    assert wet.exists()                      # yağışlı küçültülmüş asla


def test_no_deletion_when_space_is_fine(tmp_path, monkeypatch):
    red, keep = tmp_path / "reduced", tmp_path / "keep"
    red.mkdir(); keep.mkdir()
    f = _touch(keep, "LONGRANGE_LCA_20261210000000_00.h5")
    monkeypatch.setattr(c, "REDUCED", red); monkeypatch.setattr(c, "KEEP", keep)
    monkeypatch.setattr(c, "free_gb", lambda p: 30.0)
    c.ensure_free_space()
    assert f.exists()
