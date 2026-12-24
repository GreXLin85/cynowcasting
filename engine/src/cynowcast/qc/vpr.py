"""Dikey yansıtıcılık profili (VPR) düzeltmesi — uzak mesafede ışın yağışın üst kısmını görür.

Her kompozit için (iki radar birlikte), radara yakın (R_MIN–R_MAX km) yağışlı sütunlarda
  dZ(h) = Z_k(h) − Z_k0     (k0: sütunun en alçak kullanılabilir taraması, h ≤ H_K0_MAX;
                             yalnızca k taramasında da yankı varsa — koşullu profil)
farkları yükseklik kutularında medyanla toplanır → görünür (apparent) göreli profil.
Uzak pikselde, seçilen taramanın ışın yüksekliği h için:  Z_yer ≈ Z_ölçülen − dZ(h).
  - H_REF altı düzeltilmez (referans);  düzeltme [CORR_MIN, CORR_MAX] dB ile sınırlı.
  - Yeterli sütun yoksa (yağış az / konvektif seyrek) düzeltme yapılmaz.
  - Durumsuz: yalnızca o anki hacimlerden (önbellek dostu). Işın genişlemesi ihmal (v1).
Bkz. EXP-015.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from cynowcast.qc.geometry import radar_lookup

R_MIN, R_MAX = 5_000.0, 60_000.0   # m (eğik menzil)
H_K0_MAX = 1_200.0                 # m; referans taramanın en fazla yüksekliği
Z_WET = 10.0                       # dBZ; sütun "yağışlı" eşiği (referans taramada)
DZ_CLIP = (-25.0, 15.0)
H_EDGES = np.arange(0.0, 6_001.0, 250.0)
H_REF = 1_000.0
MIN_COLS = 300
MIN_BIN = 40
CORR_MIN, CORR_MAX = -6.0, 10.0
DRY = -10.0


@dataclass
class Profile:
    h: np.ndarray       # kutu merkezleri (m)
    dz: np.ndarray      # göreli profil (dB), H_REF altı 0
    n: np.ndarray       # kutu başına örnek
    n_cols: int

    def correction(self, h: np.ndarray) -> np.ndarray:
        """Işın yüksekliği h için eklenecek dB (= −dZ), sınırlı."""
        c = -np.interp(np.nan_to_num(h, nan=0.0), self.h, self.dz)
        c[np.nan_to_num(h, nan=0.0) <= H_REF] = 0.0
        return np.clip(c, CORR_MIN, CORR_MAX)


def profile(grids, cbb_max: float = 0.5) -> Profile | None:
    dzs, hs, n_cols = [], [], 0
    for g in grids:
        L = radar_lookup(g.radar)
        n = g.dbz.shape[0]
        usable = (g.cbb < cbb_max) & ~np.isnan(g.dbz)
        # en alçak kullanılabilir tarama
        k0 = np.argmax(usable, axis=0)
        has = usable.any(axis=0)
        z0 = np.take_along_axis(g.dbz, k0[None], 0)[0]
        h0 = np.take_along_axis(g.h, k0[None], 0)[0]
        r0 = np.stack([L[f"r{k}"] for k in range(n)])
        r0 = np.take_along_axis(r0, k0[None], 0)[0]
        col = has & (z0 >= Z_WET) & (h0 <= H_K0_MAX) & (r0 >= R_MIN) & (r0 <= R_MAX)
        n_cols += int(col.sum())
        for k in range(1, n):
            # koşullu profil: üst taramada da yankı olan sütunlar. Düzeltme yalnızca yankılı piksele
            # uygulandığı için bu doğru ölçek; yağış tepesinin üstü (kuru) zaten düzeltilemez.
            m = col & (k > k0) & usable[k] & (g.dbz[k] > DRY + 0.1)
            if not m.any():
                continue
            dz = np.clip(g.dbz[k][m] - z0[m], *DZ_CLIP)
            dzs.append(dz)
            hs.append(g.h[k][m])
    if n_cols < MIN_COLS or not dzs:
        return None
    dz, h = np.concatenate(dzs), np.concatenate(hs)
    idx = np.digitize(h, H_EDGES) - 1
    nb = len(H_EDGES) - 1
    med = np.full(nb, np.nan)
    cnt = np.zeros(nb, int)
    for b in range(nb):
        v = dz[idx == b]
        cnt[b] = v.size
        if v.size >= MIN_BIN:
            med[b] = np.median(v)
    hc = (H_EDGES[:-1] + H_EDGES[1:]) / 2
    ok = ~np.isnan(med)
    if ok.sum() < 3:
        return None
    med = np.interp(hc, hc[ok], med[ok])       # boşlukları doldur, uçları sabit tut
    med = np.convolve(np.pad(med, 1, mode="edge"), np.ones(3) / 3, mode="valid")
    med[hc <= H_REF] = 0.0
    return Profile(hc, med, cnt, n_cols)


def apply(z: np.ndarray, h: np.ndarray, prof: Profile | None) -> np.ndarray:
    """Yalnızca yankı olan piksellere (> DRY) uygula."""
    if prof is None:
        return z
    out = z.copy()
    wet = np.nan_to_num(z, nan=-99) > DRY + 0.1
    out[wet] = z[wet] + prof.correction(h[wet])
    return out
