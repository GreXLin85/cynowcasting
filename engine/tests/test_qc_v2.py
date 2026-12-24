"""EXP-015: speckle filtresi, VPR profili/düzeltmesi, clutter v2 uygulaması."""
import numpy as np

from cynowcast.composite.merge import RadarGrid
from cynowcast.qc import clutter, vpr
from cynowcast.qc.clutter import remove_speckle


def test_speckle_removes_small_weak_keeps_strong_and_large():
    z = np.full((20, 20), -10.0)
    z[2, 2] = 10.0                 # tek piksel, zayıf → silinir
    z[5, 5] = 30.0                 # tek piksel, güçlü → kalır
    z[10:13, 10:13] = 10.0         # 9 piksel → kalır
    z[0, 19] = np.nan              # gözlem yok korunur
    n = remove_speckle(z, -10.0, max_px=3, max_dbz=20.0)
    assert n == 1 and z[2, 2] == -10.0 and z[5, 5] == 30.0 and (z[10:13, 10:13] == 10.0).all()
    assert np.isnan(z[0, 19])


def test_speckle_mild_settings():
    z = np.full((10, 10), -10.0)
    z[1, 1:3] = 9.0                # 2 piksel → hafif ayarda kalır
    z[5, 5] = 11.0                 # 1 piksel, < 12 dBZ → silinir
    z[8, 8] = 13.0                 # 1 piksel, ≥ 12 dBZ → kalır
    remove_speckle(z, -10.0, max_px=1, max_dbz=12.0)
    assert (z[1, 1:3] == 9.0).all() and z[5, 5] == -10.0 and z[8, 8] == 13.0


def test_vpr_correction_bounds_and_reference():
    hc = (vpr.H_EDGES[:-1] + vpr.H_EDGES[1:]) / 2
    dz = np.where(hc <= vpr.H_REF, 0.0, -(hc - vpr.H_REF) / 1000 * 8)  # 8 dB/km düşüş
    p = vpr.Profile(hc, dz, np.full(hc.size, 100), 1000)
    c = p.correction(np.array([500.0, 1000.0, 2000.0, 3000.0, 5000.0, np.nan]))
    assert c[0] == 0 and c[1] == 0 and c[5] == 0
    assert 7 < c[2] < 9 and c[3] == vpr.CORR_MAX and c[4] == vpr.CORR_MAX
    z = np.array([-10.0, 5.0, np.nan]); h = np.array([2000.0, 2000.0, 2000.0])
    out = vpr.apply(z, h, p)
    assert out[0] == -10.0 and 12 < out[1] < 14 and np.isnan(out[2])  # kuru ve NaN dokunulmaz
    assert vpr.apply(z, h, None) is z


def test_vpr_profile_none_when_too_few_columns(monkeypatch):
    monkeypatch.setattr(vpr, "radar_lookup", lambda r: {f"r{k}": np.full((8, 8), 20_000.0) for k in range(3)})
    g = RadarGrid("LCA", np.full((3, 8, 8), -10.0), np.stack([np.full((8, 8), h) for h in (500., 1500., 2500.)]),
                  np.zeros((3, 8, 8)))
    assert vpr.profile([g]) is None


def test_clutter_v2_mask_applied(monkeypatch):
    m = np.zeros((2, 4, 4), bool); m[0, 1, 1] = True
    monkeypatch.setattr(clutter, "_cache_v2", {"LCA_mask": m})
    g = RadarGrid("LCA", np.full((2, 4, 4), 20.0), np.zeros((2, 4, 4)), np.zeros((2, 4, 4)))
    clutter.apply_clutter_v2(g)
    assert np.isnan(g.dbz[0, 1, 1]) and np.isfinite(g.dbz[1, 1, 1]) and np.isfinite(g.dbz[0, 0, 0])
