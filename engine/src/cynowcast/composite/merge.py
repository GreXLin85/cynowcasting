"""Polar → ızgara ve iki radarlı kompozit.

Stratejiler (EXP-003'te kıyaslandı):
  "max"      : her radarın scan0'ı, pikselde maksimum dBZ (naif referans)
  "lowest"   : her radar için CBB<cbb_max olan en alçak ışın (+PBB düzeltmesi);
               radarlar arasında ışın yüksekliği daha düşük olan seçilir
  "quality"  : "lowest" değerlerinin kalite ağırlıklı ortalaması (lineer Z)
NaN = gözlem yok (menzil dışı / tamamen engelli / ışın çok yüksek).
Kuru (eko yok) pikseller DRY_DBZ değerini alır — 'gözlenmiş ve kuru'.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from cynowcast.ingest.gamic import Volume
from cynowcast.qc.geometry import GATE_M, radar_lookup

DRY_DBZ = -10.0
MAX_BEAM_H = 5000.0  # m; bunun üstündeki ışınlar yüzey yağışını temsil etmez


@dataclass
class RadarGrid:
    radar: str
    dbz: np.ndarray      # (n_scan, ny, nx) dBZ, NaN = gözlem yok
    h: np.ndarray        # (n_scan, ny, nx) ışın yüksekliği m
    cbb: np.ndarray      # (n_scan, ny, nx)


def _gate_average(z_dbz: np.ndarray, step: float) -> np.ndarray:
    """100 m kapıları 1 km'ye lineer Z ortalamasıyla topla. undetect → kuru."""
    k = max(1, int(round(GATE_M / step)))
    nr, nb = z_dbz.shape
    nb2 = nb // k
    z = np.where(np.isnan(z_dbz), DRY_DBZ, z_dbz)[:, : nb2 * k]
    lin = 10 ** (z / 10.0)
    return 10 * np.log10(lin.reshape(nr, nb2, k).mean(axis=2))


def to_grid(vol: Volume, moment: str = "Zh", atten: bool = False, offset_db: float = 0.0) -> RadarGrid:
    """atten: X-band PHIDP zayıflama düzeltmesi; offset_db: kalibrasyon ofseti (eklenir)."""
    L = radar_lookup(vol.radar)
    az = L["az"]
    out_z, out_h, out_c = [], [], []
    for k, sw in enumerate(vol.sweeps):
        if f"r{k}" not in L or moment not in sw.moments:
            break
        zp = sw.moments[moment]
        if atten and "PHIDP" in sw.moments:
            from cynowcast.qc.attenuation import correct

            zp, _ = correct(zp, sw.moments["PHIDP"])
        if offset_db:
            zp = zp + offset_db
        g = _gate_average(zp, sw.range_step)
        # en yakın ışın (azimut dairesel)
        azs = sw.azimuth
        ai = np.searchsorted(azs, az) % len(azs)
        aj = (ai - 1) % len(azs)
        d_i = np.abs(((azs[ai] - az) + 180) % 360 - 180)
        d_j = np.abs(((azs[aj] - az) + 180) % 360 - 180)
        ray = np.where(d_i < d_j, ai, aj)
        gi = (L[f"r{k}"] // GATE_M).astype(int)
        valid = gi < g.shape[1]
        z = np.full(az.shape, np.nan, np.float32)
        z[valid] = g[ray[valid], gi[valid]]
        if sw.missing is not None and sw.missing.any():
            z[sw.missing[ray]] = np.nan   # parazitli geniş dilim: 'kuru' değil 'gözlem yok' → üst tarama / diğer radar
        cbb = L[f"cbb{k}"]
        z[cbb >= 0.999] = np.nan
        out_z.append(z)
        out_h.append(L[f"h{k}"])
        out_c.append(cbb)
    return RadarGrid(vol.radar, np.stack(out_z), np.stack(out_h), np.stack(out_c))


def lowest_usable(rg: RadarGrid, cbb_max: float = 0.5, pbb_correct: bool = True):
    """Pikselde CBB<cbb_max ve h<MAX_BEAM_H olan en alçak taramanın değeri."""
    n, ny, nx = rg.dbz.shape
    z = np.full((ny, nx), np.nan, np.float32)
    h = np.full((ny, nx), np.nan, np.float32)
    c = np.full((ny, nx), np.nan, np.float32)
    for k in range(n):
        ok = np.isnan(z) & (rg.cbb[k] < cbb_max) & (rg.h[k] < MAX_BEAM_H) & ~np.isnan(rg.dbz[k])
        zk = rg.dbz[k].copy()
        if pbb_correct:
            wet = zk > DRY_DBZ + 0.1
            zk[wet] += -10 * np.log10(1 - np.minimum(rg.cbb[k][wet], 0.95))
        z[ok], h[ok], c[ok] = zk[ok], rg.h[k][ok], rg.cbb[k][ok]
    return z, h, c


def quality(h: np.ndarray, cbb: np.ndarray) -> np.ndarray:
    """0–1 kalite: yükseklikle üstel azalma × engellenmemiş oran."""
    return np.exp(-np.nan_to_num(h, nan=1e9) / 2500.0) * (1 - np.nan_to_num(cbb, nan=1.0))


PRI_MAX_H = 2500.0  # m — "lcapri": LCA'nın tercih edildiği en yüksek ışın (ADR-002)


def composite(grids: list[RadarGrid], method: str = "lowest", cbb_max: float = 0.5, vpr=None):
    """Dönüş: (dbz, quality, height). NaN = hiçbir radar gözlemlemiyor.
    vpr: qc.vpr.Profile → seçilen ışının yüksekliğine göre yere indirgeme (EXP-015)."""
    if method == "max":
        zs = np.stack([g.dbz[0] for g in grids])
        z = np.nanmax(np.where(np.isnan(zs), -np.inf, zs), axis=0)
        z[np.isinf(z)] = np.nan
        hs = np.stack([g.h[0] for g in grids])
        return z, np.where(np.isnan(z), 0, 0.5), np.nanmin(hs, axis=0)
    parts = [lowest_usable(g, cbb_max) for g in grids]
    if vpr is not None:
        from cynowcast.qc.vpr import apply as vpr_apply
        parts = [(vpr_apply(z, h, vpr), h, c) for z, h, c in parts]
    zs = np.stack([p[0] for p in parts])
    hs = np.stack([p[1] for p in parts])
    qs = np.stack([quality(p[1], p[2]) for p in parts])
    qs[np.isnan(zs)] = 0.0
    if method == "lowest":
        hh = np.where(np.isnan(zs), np.inf, hs)
        pick = np.argmin(hh, axis=0)
        z = np.take_along_axis(zs, pick[None], 0)[0]
        q = np.take_along_axis(qs, pick[None], 0)[0]
        h = np.take_along_axis(hs, pick[None], 0)[0]
        return z, q, h
    if method == "lcapri":
        # LCA (grids[0]) ışını ≤ PRI_MAX_H ise LCA; değilse en alçak ışın (batıda PFO alçaktan görür).
        hh = np.where(np.isnan(zs), np.inf, hs)
        pick = np.argmin(hh, axis=0)
        pick[~np.isnan(zs[0]) & (hs[0] <= PRI_MAX_H)] = 0
        z = np.take_along_axis(zs, pick[None], 0)[0]
        q = np.take_along_axis(qs, pick[None], 0)[0]
        h = np.take_along_axis(hs, pick[None], 0)[0]
        return z, q, h
    if method == "priority":
        # Sıralı öncelik (grids sırası, ör. LCA önce): ilk radar gözlüyorsa o; yoksa sıradaki.
        # Radarlar arası piksel piksel geçişi azaltır (EXP-003b: geçiş sınırları sahte başlangıç üretiyor).
        z, q, h = zs[0].copy(), qs[0].copy(), hs[0].copy()
        for k in range(1, len(parts)):
            fill = np.isnan(z) & ~np.isnan(zs[k])
            z[fill], q[fill], h[fill] = zs[k][fill], qs[k][fill], hs[k][fill]
        return z, q, h
    if method.startswith("union"):
        # EXP-020: LCA, PFO'dan ~9 dB düşük okuyor → LCA'nın kaçırdığı yankı PFO'dan alınır (pikselde büyük olan).
        # "union3500": PFO yalnızca ışını ≤ 3500 m ise (veya LCA görmüyorsa) katılır; yüksek ışın yere ulaşmayan yağışı görebilir.
        hmax = float(method[5:] or "inf")
        z, q, h = zs[0].copy(), qs[0].copy(), hs[0].copy()
        for k in range(1, len(parts)):
            take = ~np.isnan(zs[k]) & (np.isnan(z) | ((hs[k] <= hmax) & (zs[k] > z)))
            z[take], q[take], h[take] = zs[k][take], qs[k][take], hs[k][take]
        return z, q, h
    if method == "quality":
        lin = np.where(np.isnan(zs), 0.0, 10 ** (zs / 10))
        wsum = qs.sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            z = 10 * np.log10((lin * qs).sum(axis=0) / wsum)
            h = np.nansum(np.nan_to_num(hs) * qs, axis=0) / wsum
        z[wsum <= 0] = np.nan
        return z.astype(np.float32), qs.max(axis=0), h
    raise ValueError(method)
