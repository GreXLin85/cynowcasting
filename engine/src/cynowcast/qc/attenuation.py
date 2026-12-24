"""X-band zayıflama düzeltmesi (PHIDP tabanlı, Bringi et al. 1990 doğrusal yaklaşım).

PIA(r) = α · [Φdp(r) − Φdp,0]   (dB, tek yön → Z için 2-yön zaten α'ya dahil)
X-band için α ≈ 0.25–0.33 dB/° (sıcaklık ve DSD'ye bağlı); varsayılan 0.28.
Φdp: yalnızca Zh > 10 dBZ kapılarında, ışın boyunca medyan filtre, sistem
ofseti = ilk geçerli kapıların medyanı, sonra kümülatif maksimum (monoton).
PIA üst sınırı MAX_PIA (ör. 20 dB): bunun üstü güvenilmez → kalite düşer.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import median_filter

ALPHA = 0.28
MAX_PIA = 20.0


def pia_from_phidp(zh: np.ndarray, phidp: np.ndarray, alpha: float = ALPHA,
                   win: int = 15, min_dbz: float = 10.0) -> np.ndarray:
    """zh, phidp: (nrays, nbins), NaN = undetect. Dönüş PIA (dB), aynı boyut."""
    rain = np.nan_to_num(zh, nan=-99) > min_dbz
    ph = np.where(rain, phidp, np.nan)
    # NaN'ları ışın boyunca ileri doldur (medyan filtre NaN sevmez)
    filled = ph.copy()
    nr, nb = ph.shape
    idx = np.where(~np.isnan(filled), np.arange(nb)[None, :], 0)
    np.maximum.accumulate(idx, axis=1, out=idx)
    filled = filled[np.arange(nr)[:, None], idx]
    first = np.argmax(~np.isnan(ph), axis=1)
    has = (~np.isnan(ph)).any(axis=1)
    filled[np.isnan(filled)] = 0.0
    sm = median_filter(filled, size=(1, win), mode="nearest")
    # sistem ofseti: ilk 'win' geçerli kapının medyanı
    off = np.zeros(nr, np.float32)
    for i in np.flatnonzero(has):
        seg = ph[i, first[i]: first[i] + 10 * win]
        seg = seg[~np.isnan(seg)][:win]
        off[i] = np.median(seg) if seg.size else 0.0
    dphi = sm - off[:, None]
    # ilk yağış kapısından önce 0
    before = np.arange(nb)[None, :] < first[:, None]
    dphi[before | ~has[:, None]] = 0.0
    dphi = np.maximum.accumulate(np.clip(dphi, 0, None), axis=1)
    return np.minimum(alpha * dphi, MAX_PIA).astype(np.float32)


def correct(zh: np.ndarray, phidp: np.ndarray, alpha: float = ALPHA) -> tuple[np.ndarray, np.ndarray]:
    pia = pia_from_phidp(zh, phidp, alpha)
    return zh + pia, pia
