"""STEPS nokta olasılığı + RainNet karması (EXP-010, ADR-007).

P = σ(b0 + b1·logit(P_steps) + b2·frac(RN ≥ 0.1) + b3·log(ort(RN) + 0.01)), öznitelikler nokta
çevresindeki aynı komşuluk diskinde (r = R0 + RK·τ). Katsayılar öncü dakikasına göre
doğrusal ara değerlenir (9…56 dk dışında uçtaki değer). RainNet 2 km'de, girdi ham yağış × 10^(cal_db/16)
(eğitimdeki sabit ölçek; operasyonel MFB ofsetinden bağımsız), çıktı yine ham birimde saklanır.
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.nowcast.methods import DT_S

log = logging.getLogger("blend")
COEF_PATH = Path(__file__).with_name("blend_coef.json")
WEIGHTS = DATA_DIR / "models" / "rainnet_weights.h5"
EPS = 1e-4


@lru_cache(maxsize=1)
def coef() -> dict:
    c = json.loads(COEF_PATH.read_text())
    c["coef"] = np.asarray(c["coef"], float)
    c["lead_min"] = np.asarray(c["lead_min"], float)
    return c


@lru_cache(maxsize=1)
def _net():
    import torch
    from cynowcast.nowcast import rainnet
    torch.set_num_threads(4)
    return rainnet.load(WEIGHTS)


def available() -> bool:
    if not WEIGHTS.exists():
        return False
    try:
        import torch  # noqa: F401
    except ImportError:
        return False
    return True


def rn_fields(r_raw: np.ndarray, lead_min: np.ndarray) -> np.ndarray:
    """r_raw (T≥4, ny, nx) ham mm/h (NaN = gözlem yok) → (L, ny, nx) RainNet ham birim, lead_min'e ara değerli."""
    from cynowcast.nowcast import rainnet
    c = coef()
    mul = 10 ** (c["cal_db"] / 16)
    step = DT_S / 60
    n = int(np.ceil(float(np.max(lead_min)) / step))
    out = rainnet.predict(_net(), r_raw[-4:] * mul, n, scale=c["rn_scale"]) / mul
    t = np.arange(0, n + 1) * step
    stack = np.concatenate([np.nan_to_num(r_raw[-1:]), out])
    res = np.empty((len(lead_min),) + out.shape[1:], np.float32)
    for k, m in enumerate(lead_min):
        a = min(int(m // step), n - 1)
        w = (m - t[a]) / step
        res[k] = (1 - w) * stack[a] + w * stack[a + 1]
    return res


def prob(p_steps: float, rn_vals: np.ndarray, lead_min: float) -> float:
    c = coef()
    b = np.array([np.interp(lead_min, c["lead_min"], c["coef"][:, q]) for q in range(c["coef"].shape[1])])
    p = min(max(p_steps, EPS), 1 - EPS)
    x = np.array([1.0, np.log(p / (1 - p)), float((rn_vals >= 0.1).mean()) if rn_vals.size else 0.0,
                  np.log(float(rn_vals.mean()) + 0.01) if rn_vals.size else np.log(0.01)])
    return float(1 / (1 + np.exp(-b @ x)))
