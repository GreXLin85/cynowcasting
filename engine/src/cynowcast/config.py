"""Ortak sabitler ve yollar."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.environ.get("CYNOWCAST_DATA", ROOT / "data"))

# Girne merkez (Kyrenia)
GIRNE = (35.3364, 33.3182)

# Radarlar (GAMIC /where kökünden okunan değerler)
RADARS = {
    "LCA": {"lat": 34.93654, "lon": 33.56654, "alt": 100.0, "max_range_m": 249_000},
    "PFO": {"lat": 34.77085, "lon": 32.54716, "alt": 392.0, "max_range_m": 350_000},
}

# Operasyonel motor ayarları — seçimler docs/decisions/ ADR'lerine dayanır.
ENGINE = {
    "composite": "union3500",  # ADR-009 (EXP-020): pikselde LCA/PFO büyüğü, PFO ışını ≤ 3,5 km; LCA ~9 dB düşük okuyor
    "atten": False,            # ADR-002 (EXP-002)
    "zr": (200.0, 1.6, 7.0),   # a, b, min_dbz — ADR-005 (EXP-004)
    "method": "steps",         # ADR-003 (EXP-006/009)
    "motion": "LK",            # ADR-003 (EXP-005)
    "n_ens": 20,               # ADR-003 (EXP-009: 10→20 üye Brier −%3, maliyet ×2)
    "scale": 2,                # ADR-003 (EXP-009: 2 km ≈ 1 km becerisi, ~30× ucuz, döngü ~1.6 GB RSS)
    "n_hist": 4,
    "lead_step_min": 5,
    "blend": True,             # ADR-007 (EXP-010): STEPS + RainNet lojistik karması, BSS +%14 (9 dk) … +%87 (56 dk)
    "clutter_v": 2,            # ADR-008 (EXP-015): dinamik dikey-süreklilik haritası; Baf batısı deniz yankısı (~%9 yankı alanı)
    "speckle": False,          # ADR-008: tek piksel silme yanlış alarmı azaltıyor ama Girne isabeti kaybettiriyor → kapalı
    "rfi": True,               # ADR-010 (EXP-021): PFO'ya karışan dış verici çizgilerini kutupsal uzayda temizle
    "vpr": False,              # ADR-008: Troodos'ta CSI +, kuzeyde (yağış gölgesi) yanlış alarm + → kapalı
}
# Kalibrasyon ofseti için başlangıç (prior) — ADR-005
CAL_PRIOR_DB = 10.0  # literatür 9–20 dB düşük sapma; ilk 18 çift medyanı 12.5 dB
