"""Dış verici (RF) paraziti filtresi — kutupsal uzayda, ızgaraya geçmeden önce (EXP-021, ADR-010).

PFO'da başka vericiler alıcıyı doyuruyor: bozuk ışında filtresiz yansıtıcılık (UZh) tüm menzilde
gürültünün onlarca dB üstünde (Z ∝ r² çizgisi). GAMIC'in azimut yönlü filtresi bu değerleri ±1 ışındaki
Zh'ye sızdırıyor; orada UZh gürültüdeyken Zh 60–70 dBZ görünebiliyor. Üç kural:
  1) bozuk ışın : uzak (r > 50 km) kapıların > RAY_FRAC'ında UZh, gürültünün > 20 dB üstünde; ya da (GAMIC
                  kısmen sildiyse) uzak yankılı kapıların ortanca SNR'si > 40 dB (yağmurda 0–25)
                  ve bunlar ≥ 100 km'ye yayılmış → ışın atılır, boşluk ≤ MAX_GAP ise iki yanındaki sağlam ışınlardan doldurulur, değilse 'gözlem yok'.
  2) sızıntı    : Zh − UZh > 30 dB; ya da > 10 dB ve bitişik ışın bozuk → kapı kuru sayılır.
                  (10–30 dB tek başına parazit değil: GAMIC yağmurda süzülen kapıyı komşudan dolduruyor.)
  3) yalnız ışın: yağışlı kapının UZh'si iki yan ışının UZh'sinden > 20 dB güçlü ve SNR > 45 dB → kapı kuru.
LCA'da parazit yok (Zh hiçbir zaman UZh'yi aşmıyor); filtre orada fiilen etkisiz.
"""
from __future__ import annotations

import numpy as np

NOISE_DB = -45.0      # UZh − 20·log10(r_km), yankısız kapı (PFO −45, LCA −50)
FAR_KM, NEAR_KM = 50.0, 5.0
RAY_SNR, RAY_FRAC = 20.0, 0.5
MED_SNR, MED_MIN, ECHO_SNR, SPAN_KM = 40.0, 10, 10.0, 100.0
LEAK_DB, LEAK_NEAR_DB = 30.0, 10.0
LONE_DB, LONE_SNR = 20.0, 45.0
WET = 7.0
MAX_GAP = 3


def clean_sweep(zh: np.ndarray, uzh: np.ndarray, range_step: float) -> tuple[np.ndarray, np.ndarray, dict]:
    """zh, uzh: (nrays, nbins) dBZ, azimuta göre sıralı, NaN = undetect.
    Dönüş: (temiz zh, gözlem-yok ışın maskesi, sayaçlar)."""
    n, nb = zh.shape
    rk = (np.arange(nb) + 0.5) * range_step / 1000.0
    z, u = np.nan_to_num(zh, nan=-99.0), np.nan_to_num(uzh, nan=-99.0)
    snr = u - (20 * np.log10(rk) + NOISE_DB).astype(np.float32)
    far = rk > FAR_KM
    y = snr[:, far]
    bad = (y > RAY_SNR).mean(1) > RAY_FRAC if far.any() else np.zeros(n, bool)
    # ortanca > MED_SNR  ⇔  yankılı kapıların yarıdan fazlası MED_SNR üstünde
    sm = y > MED_SNR
    echo, strong = (y > ECHO_SNR).sum(1), sm.sum(1)
    span = (sm.shape[1] - np.argmax(sm[:, ::-1], 1) - np.argmax(sm, 1)) * range_step / 1000.0   # tek hücre ≪ 100 km
    bad |= (strong >= MED_MIN) & (strong > 0.5 * echo) & (span > SPAN_KM)
    near_bad = np.roll(bad, 1) | np.roll(bad, -1)
    wet = z >= WET
    d = z - u
    leak = (d > LEAK_DB) | ((d > LEAK_NEAR_DB) & near_bad[:, None])
    side = np.maximum(np.roll(u, 1, 0), np.roll(u, -1, 0))
    lone = wet & ~leak & (u - side > LONE_DB) & (snr > LONE_SNR) & (rk > NEAR_KM)
    stats = {"rays": int(bad.sum()), "leak": int(leak[~bad].sum()), "lone": int(lone[~bad].sum()), "missing": 0}
    missing = np.zeros(n, bool)
    if not (stats["rays"] or stats["leak"] or stats["lone"]):
        return zh, missing, stats
    out = zh.copy()
    out[leak | lone] = np.nan
    good = np.flatnonzero(~bad)
    if good.size == 0:
        return out, np.ones(n, bool), stats | {"missing": n}
    for i in np.flatnonzero(bad):
        p = np.searchsorted(good, i)
        a, b = good[p - 1], good[p % good.size]              # dairesel komşu sağlam ışınlar
        da, db = (i - a) % n, (b - i) % n
        if da + db - 1 > MAX_GAP:
            missing[i] = True
            out[i] = np.nan
            continue
        wa = db / (da + db)
        lin = wa * np.where(np.isnan(out[a]), 0, 10 ** (out[a] / 10)) + (1 - wa) * np.where(np.isnan(out[b]), 0, 10 ** (out[b] / 10))
        with np.errstate(divide="ignore"):
            out[i] = np.where(lin > 0, 10 * np.log10(lin), np.nan)
    stats["missing"] = int(missing.sum())
    return out, missing, stats


def clean_volume(vol) -> dict:
    """Hacmin Zh'sini yerinde temizler; 'gözlem yok' ışınlarını sweep.missing'e yazar. UZh yoksa dokunmaz."""
    tot = {"rays": 0, "leak": 0, "lone": 0, "missing": 0}
    for s in vol.sweeps:
        if "Zh" not in s.moments or "UZh" not in s.moments:
            continue
        s.moments["Zh"], s.missing, st = clean_sweep(s.moments["Zh"], s.moments["UZh"], s.range_step)
        for k in tot:
            tot[k] += st[k]
    return tot
