"""EXP-021: dış verici paraziti filtresi."""
import numpy as np

from cynowcast.composite.merge import DRY_DBZ, to_grid
from cynowcast.ingest.gamic import Sweep, Volume
from cynowcast.qc.interference import NOISE_DB, clean_sweep

N, NB, STEP = 360, 3000, 100.0
LR = 20 * np.log10((np.arange(NB) + 0.5) * STEP / 1000)


def rain():
    """Temiz yağmur: 100–140. ışınlar, 60–90 km, 35 dBZ; UZh = Zh."""
    z = np.full((N, NB), np.nan, np.float32)
    z[100:140, 600:900] = 35.0
    return z, z.copy()


def jam(z, u, i, leak=True):
    u[i] = LR + NOISE_DB + 62
    z[i] = np.nan                         # işlemci bozuk ışını siler …
    if leak:
        for j in (i - 1, i + 1):          # … ama komşulara sızdırır (UZh orada gürültüde/boş)
            z[j, ::2] = (LR + NOISE_DB + 62)[::2]


def test_clean_rain_untouched():
    z, u = rain()
    o, miss, st = clean_sweep(z, u, STEP)
    assert o is z and not miss.any() and not any(st.values())


def test_jammed_ray_and_leaks_removed_rain_restored():
    z, u = rain()
    jam(z, u, 120); jam(z, u, 250)
    o, miss, st = clean_sweep(z, u, STEP)
    assert st["rays"] == 2 and not miss.any()
    assert np.nanmax(o) < 36                                   # 60–70 dBZ çizgiler gitti
    assert np.isnan(o[249:252]).all()                          # yağmursuz yönde hiçbir şey kalmadı
    assert np.nanmin(o[120, 600:900]) > 30                     # silinen ışındaki yağmur komşulardan geri geldi


def test_partly_blanked_jam_ray_detected():
    z, u = rain()
    g = np.arange(500, NB, 25)                                 # yalnızca dağınık kapılar kalmış
    z[200, g] = u[200, g] = (LR + NOISE_DB + 60)[g]
    o, _, st = clean_sweep(z, u, STEP)
    assert st["rays"] == 1 and np.isnan(o[200]).all()


def test_strong_compact_cell_kept():
    z = np.full((N, NB), np.nan, np.float32)
    z[50:54, 1000:1100] = 55.0                                 # 100 km'de 10 km'lik çok kuvvetli hücre
    o, miss, st = clean_sweep(z, z.copy(), STEP)
    assert st["rays"] == 0 and (np.nan_to_num(o[50:54, 1000:1100]) == 55).all()


def test_moderate_fill_in_rain_kept():
    z, u = rain()
    u[120, 600:900] = 18.0                                     # süzülmüş kapı, işlemci komşudan doldurmuş (fark 17 dB)
    o, _, _ = clean_sweep(z, u, STEP)
    assert (o[120, 600:900] == 35).all()


def test_wide_gap_is_missing_not_dry():
    z, u = rain()
    for i in range(200, 210):
        jam(z, u, i, leak=False)
    o, miss, st = clean_sweep(z, u, STEP)
    assert miss[200:210].all() and miss.sum() == 10
    az = np.arange(N) + 0.5
    g = to_grid(Volume("PFO", None, 0, 0, 0, [Sweep(0.5, az, STEP, NB, {"Zh": o}, miss)]))
    g0 = to_grid(Volume("PFO", None, 0, 0, 0, [Sweep(0.5, az, STEP, NB, {"Zh": o})]))
    gone = np.isnan(g.dbz) & ~np.isnan(g0.dbz)
    assert gone.any() and (g0.dbz[gone] == DRY_DBZ).all()
