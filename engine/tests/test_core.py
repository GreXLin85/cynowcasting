import h5py
import numpy as np
import pytest

from cynowcast.composite.merge import RadarGrid, composite, lowest_usable
from cynowcast.ingest.gamic import parse_name, read_volume
from cynowcast.point.events import PointSeries, extract_events, sample_point
from cynowcast.qc.geometry import beam_block_frac, beam_height


def test_parse_name_is_utc():
    r, t = parse_name("/x/LONGRANGE_LCA_20261212130807_00.h5")
    assert r == "LCA" and t.isoformat() == "2026-12-12T13:08:07+00:00"
    with pytest.raises(ValueError):
        parse_name("foo.h5")


def test_gamic_decode_and_azimuth_sort(tmp_path):
    p = tmp_path / "LONGRANGE_PFO_20260101000000_00.h5"
    with h5py.File(p, "w") as f:
        f.create_group("where").attrs.update({"lat": 34.7, "lon": 32.5, "height": 392.0})
        s = f.create_group("scan0")
        s.create_group("how").attrs.update({"elevation": 0.5, "range_step": 100.0, "range_samples": 1, "bin_count": 4})
        rh = np.zeros(3, dtype=[("azimuth_start", "<f8"), ("azimuth_stop", "<f8")])
        rh["azimuth_start"] = [200.0, 0.0, 100.0]
        rh["azimuth_stop"] = [201.0, 1.0, 101.0]
        s.create_dataset("ray_header", data=rh)
        raw = np.array([[0, 1, 65535, 32768]] * 3, dtype=np.uint16)
        raw[0, 1] = 2  # 200° ışını farklı
        d = s.create_dataset("moment_0", data=raw)
        d.attrs.update({"moment": "Zh", "dyn_range_min": -64.0, "dyn_range_max": 128.0})
    v = read_volume(p)
    sw = v.sweeps[0]
    np.testing.assert_allclose(sw.azimuth, [0.5, 100.5, 200.5])
    z = sw.moments["Zh"]
    assert np.isnan(z[0, 0])                       # raw 0 = undetect
    assert z[0, 1] == pytest.approx(-64.0)         # raw 1 = dyn_min
    assert z[0, 2] == pytest.approx(128.0)         # raw max = dyn_max
    assert z[2, 1] > z[0, 1]                       # sıralama sonrası 200° ışını en sonda


def test_beam_height_matches_standard_formula():
    # 0.5° @ 50 km, 100 m anten: ~684 m (4/3 Dünya)
    assert beam_height(np.array(50_000.0), 0.5, 100.0) == pytest.approx(684, abs=5)


def test_beam_block_frac_limits():
    a = np.array([500.0])
    assert beam_block_frac(np.array([0.0]), np.array([2000.0]), a)[0] == 0.0
    assert beam_block_frac(np.array([3000.0]), np.array([2000.0]), a)[0] == 1.0
    assert beam_block_frac(np.array([2000.0]), np.array([2000.0]), a)[0] == pytest.approx(0.5)


def _grid(radar, z, h, c):
    return RadarGrid(radar, np.array(z, np.float32), np.array(h, np.float32), np.array(c, np.float32))


def test_lowest_usable_skips_blocked_sweep():
    g = _grid("LCA", [[[30.0]], [[20.0]]], [[[700.0]], [[1400.0]]], [[[1.0]], [[0.2]]])
    z, h, c = lowest_usable(g, 0.5, pbb_correct=False)
    assert z[0, 0] == 20.0 and h[0, 0] == 1400.0


def test_composite_prefers_lower_beam_and_nan_when_unobserved():
    a = _grid("LCA", [[[25.0, np.nan]]], [[[1400.0, 1400.0]]], [[[0.0, 0.0]]])
    b = _grid("PFO", [[[35.0, np.nan]]], [[[4600.0, 4600.0]]], [[[0.0, 0.0]]])
    z, q, h = composite([a, b], "lowest")
    assert z[0, 0] == 25.0
    assert np.isnan(z[0, 1])  # hiçbir radar görmüyor → NaN, kuru değil


def test_sample_point_disk_and_edges():
    f = np.zeros((1, 11, 11))
    f[0, 5, 5] = 1
    assert sample_point(f, 5, 5, 1.0).sum() == 1
    assert sample_point(f, 0, 0, 2.0).shape[-1] > 0  # kenarda patlamaz


def _series(p, obs=1.0, r=1.0):
    m = np.arange(61, dtype=float)
    p = np.asarray(p, float)
    return PointSeries(m, p, p * 0, p * r, p * r * 2, np.full(61, obs))


def test_no_data_is_never_no_rain():
    s = _series(np.zeros(61), obs=0.2)
    sm = extract_events(s, data_age_min=5)
    assert sm.status == "no_data"
    assert "yağmur yok" not in sm.headline.lower()
    assert "anlamına gelmez" in sm.subline


def test_stale_data_blocks_forecast():
    assert extract_events(_series(np.zeros(61)), data_age_min=45).status == "no_data"


def test_dry_hour():
    sm = extract_events(_series(np.zeros(61)), data_age_min=3)
    assert sm.status == "ok" and sm.raining_now is False and not sm.events
    assert sm.headline == "Önümüzdeki 1 saat yağmur yok"


def test_onset_interval_and_duration():
    p = np.zeros(61)
    p[12:40] = np.linspace(0.2, 1.0, 28)
    p[18:35] = 0.95
    sm = extract_events(_series(p, r=1.5), data_age_min=3)
    st = sm.events[0]
    assert st.kind == "start" and st.earliest <= st.likely <= st.latest
    assert "başlıyor" in sm.headline and "dk" in sm.headline
    assert sm.peak_class in ("orta", "hafif")
    assert any(e.kind == "stop" for e in sm.events)


def test_raining_now_then_stops():
    p = np.r_[np.full(20, 0.95), np.linspace(0.9, 0.0, 10), np.zeros(31)]
    sm = extract_events(_series(p), data_age_min=3)
    assert sm.raining_now and sm.events[0].kind == "stop"
    assert "diniyor" in sm.headline


def test_series_shift_uses_age():
    from cynowcast.point.events import point_series
    L = 16
    lead = np.arange(5, 81, 5, dtype=float)
    ens = np.zeros((1, L, 5, 5), np.float32)
    ens[:, lead >= 20] = 5.0  # t0+20 dk'dan sonra yağış
    obs = np.ones((L, 5, 5), np.float32)
    now = np.zeros((5, 5), np.float32)
    s0 = point_series(ens, obs, lead, now, now > -1, 2, 2, shift_min=0)
    s10 = point_series(ens, obs, lead, now, now > -1, 2, 2, shift_min=10)
    on0 = int(np.argmax(s0.p_rain >= 0.5)); on10 = int(np.argmax(s10.p_rain >= 0.5))
    assert on0 - on10 == 10  # veri 10 dk yaşlıysa başlangıç 10 dk daha yakın


def test_offset_scales_intensity_not_mask():
    """ADR-005: kalibrasyon ofseti yağış maskesini genişletmez, yalnızca şiddeti ölçekler."""
    import numpy as np
    from cynowcast.composite.series import dbz_to_rain
    z = np.array([0.0, 6.9, 7.0, 30.0, np.nan], dtype=np.float32)
    r0, r12 = dbz_to_rain(z), dbz_to_rain(z, offset_db=12.0)
    assert (r12[:2] == 0).all() and np.isnan(r12[-1])
    assert np.allclose(r12[2:4] / r0[2:4], 10 ** (12 / 16))


def test_mfb_median_robust_to_mountain_station():
    from cynowcast.calibration import mfb
    pairs = [{"station": "kıyı", "gauge_mm10": 1.0, "radar_mm10": 0.2}] * 20 + \
            [{"station": "dağ", "gauge_mm10": 10.0, "radar_mm10": 0.01}] * 5
    d = mfb(pairs, heights={"kıyı": 100, "dağ": 1100})
    assert d["n_wet"] == 20
    assert abs(d["offset_db"] - 11.18) < 0.01  # 16·log10(1/0.2); dağ istasyonu dışarıda


def test_possible_rain_gives_probability_and_window():
    """EXP-008: 0.2 ≤ P < 0.5 → 'Yağmur olabilir', yüzde ve zaman aralığıyla."""
    p = np.zeros(61)
    p[20:40] = 0.35
    sm = extract_events(_series(p), data_age_min=8)
    assert sm.headline == "Yağmur olabilir"
    assert "%40" in sm.subline and "dk içinde" in sm.subline


def test_blend_monotonic_and_bounded():
    from cynowcast.nowcast.blend import prob
    lo = prob(0.1, np.full(20, 0.0), 9)
    mid = prob(0.5, np.full(20, 0.5), 9)
    hi = prob(0.9, np.full(20, 3.0), 9)
    assert 0 < lo < mid < hi < 1
    assert prob(0.5, np.full(20, 0.5), 30) == prob(0.5, np.full(20, 0.5), 30)  # deterministik
    assert prob(0.0, np.array([]), 9) < 0.05                                   # disk boşsa kuru


def test_point_series_blend_uses_scaled_threshold():
    from cynowcast.point.events import point_series
    ens = np.full((4, 2, 21, 21), 0.5, np.float32)          # kalibre birimde 0.5 mm/h
    obs = np.ones((2, 21, 21), np.float32)
    now = np.zeros((21, 21), np.float32)
    a = point_series(ens, obs, np.array([10.0, 20.0]), now, now.astype(bool) | True, 10, 10, thr=0.1)
    b = point_series(ens, obs, np.array([10.0, 20.0]), now, now.astype(bool) | True, 10, 10, thr=0.6)
    assert a.p_rain[15] == 1.0 and b.p_rain[15] == 0.0      # eşik ölçeklenince ham 0.1 altı kuru sayılır
