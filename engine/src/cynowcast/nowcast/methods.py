"""Nowcast yöntemleri — tek arayüz.

forecast(method, rain_hist, leads, **kw) -> Forecast
  rain_hist : (T, ny, nx) mm/h, NaN = gözlem yok (son eleman = t0)
  leads     : giriş zaman adımı biriminde öncüler (örn. dk/9.333)
Dönüş: det (L, ny, nx) deterministik alan, ens (M, L, ny, nx) veya None,
       obs (L, ny, nx) taşınmış gözlem maskesi (1 = kaynak piksel gözlenmiş).
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np

from cynowcast.nowcast.pysteps_io import RAIN_THR, db, precip, to_dataset

DT_S = 560  # ~9 dk 20 sn
KM_PER_PX = 1.0


@dataclass
class Forecast:
    det: np.ndarray
    ens: np.ndarray | None
    obs: np.ndarray
    velocity: np.ndarray
    seconds: float
    info: dict = field(default_factory=dict)


def _motion(dsb, method: str):
    from pysteps import motion

    if method == "LK":
        return motion.get_method("LK")(dsb.isel(time=slice(-3, None)))
    if method == "VET":
        return motion.get_method("VET")(dsb.isel(time=slice(-3, None)), verbose=False)
    if method == "DARTS":
        n = dsb.sizes["time"]
        return motion.get_method("DARTS")(dsb, N_t=max(1, n - 2))
    if method == "proesmans":
        return motion.get_method("proesmans")(dsb.isel(time=slice(-2, None)))
    raise ValueError(method)


def _vel(ds) -> np.ndarray:
    return np.stack([ds["velocity_x"].values, ds["velocity_y"].values])


def advect(field_: np.ndarray, velocity: np.ndarray, leads, outval=0.0) -> np.ndarray:
    from pysteps.extrapolation.semilagrangian import extrapolate

    return extrapolate(field_.astype(np.float64), velocity, list(leads), outval=outval)


def _from_db(x: np.ndarray) -> np.ndarray:
    r = 10 ** (x / 10.0)
    r[r < RAIN_THR] = 0.0
    return r


def _coarsen(x: np.ndarray, f: int) -> np.ndarray:
    """(..., ny, nx) → f×f blok ortalaması; tamamen NaN bloklar NaN kalır."""
    *lead, ny, nx = x.shape
    b = x.reshape(*lead, ny // f, f, nx // f, f)
    with np.errstate(invalid="ignore"), __import__("warnings").catch_warnings():
        __import__("warnings").simplefilter("ignore", RuntimeWarning)
        return np.nanmean(b, axis=(-3, -1))


def _refine(x: np.ndarray | None, f: int) -> np.ndarray | None:
    if x is None:
        return None
    return np.repeat(np.repeat(x, f, axis=-2), f, axis=-1)


def forecast(method: str, rain_hist: np.ndarray, leads, motion: str = "LK",
             n_ens: int = 10, seed: int = 42, t0: datetime | None = None,
             motion_ds=None, scale: int = 1) -> Forecast:
    """scale>1: yöntemi scale×scale km ızgarada çalıştır, sonucu 1 km'ye geri aç."""
    if scale > 1:
        global KM_PER_PX
        old = KM_PER_PX
        KM_PER_PX = old * scale
        try:
            fc = forecast(method, _coarsen(rain_hist, scale), leads, motion, n_ens, seed, t0, motion_ds, 1)
        finally:
            KM_PER_PX = old
        fc.det, fc.ens, fc.obs = _refine(fc.det, scale), _refine(fc.ens, scale), _refine(fc.obs, scale)
        fc.velocity = _refine(fc.velocity, scale) * scale
        fc.info["scale_km"] = scale
        return fc
    t_start = time.perf_counter()
    leads = list(leads)
    obs_now = (~np.isnan(rain_hist[-1])).astype(np.float64)
    t0 = t0 or datetime(2000, 1, 1, tzinfo=timezone.utc)
    T = rain_hist.shape[0]
    if method == "persistence":
        R0 = np.nan_to_num(rain_hist[-1], nan=0.0)
        L = len(leads)
        return Forecast(np.repeat(R0[None], L, 0).astype(np.float32), None,
                        np.repeat(obs_now[None], L, 0).astype(np.float32),
                        np.zeros((2,) + R0.shape, np.float32), time.perf_counter() - t_start,
                        {"method": "persistence", "motion": "none"})
    ds = to_dataset(rain_hist, t0, DT_S)
    dsb = db(ds)
    mv = motion_ds if motion_ds is not None else _motion(dsb, motion)
    vel = _vel(mv)
    obs = advect(obs_now, vel, leads, outval=0.0)
    ens = None
    R0 = np.nan_to_num(rain_hist[-1], nan=0.0)

    from pysteps import nowcasts

    if method == "persistence":
        det = np.repeat(R0[None], len(leads), axis=0)
        obs = np.repeat(obs_now[None], len(leads), axis=0)
    elif method == "extrap":
        det = advect(R0, vel, leads, outval=0.0)
    elif method in ("sprog", "steps"):
        dsm = dsb.copy()
        dsm["velocity_x"], dsm["velocity_y"] = mv["velocity_x"], mv["velocity_y"]
        thr = float(dsb[dsb.attrs["precip_var"]].attrs["threshold"])
        if method == "sprog":
            out = nowcasts.get_method("sprog")(dsm, leads, precip_thr=thr, n_cascade_levels=6,
                                                ar_order=2 if T >= 3 else 1, probmatching_method="cdf")
            det = _from_db(np.nan_to_num(precip(out), nan=-15.0))
        else:
            out = nowcasts.get_method("steps")(dsm, leads, n_ens_members=n_ens, n_cascade_levels=6,
                                                precip_thr=thr, kmperpixel=KM_PER_PX, timestep=DT_S / 60,
                                                ar_order=2 if T >= 3 else 1, mask_method="incremental",
                                                probmatching_method="cdf", seed=seed, num_workers=4)
            ens = _from_db(np.nan_to_num(precip(out), nan=-15.0))
            det = ens.mean(axis=0)
    elif method == "anvil":
        dsl = ds.copy()
        dsl["velocity_x"], dsl["velocity_y"] = mv["velocity_x"], mv["velocity_y"]
        out = nowcasts.get_method("anvil")(dsl, leads, ar_order=2 if T >= 4 else 1, num_workers=4)
        det = np.nan_to_num(precip(out), nan=0.0)
        det[det < RAIN_THR] = 0.0
    elif method == "linda":
        dsl = ds.copy()
        dsl["velocity_x"], dsl["velocity_y"] = mv["velocity_x"], mv["velocity_y"]
        out = nowcasts.get_method("linda")(dsl, leads, add_perturbations=False, kmperpixel=KM_PER_PX,
                                            timestep=DT_S / 60, num_workers=4, max_num_features=15)
        det = np.nan_to_num(precip(out), nan=0.0)
        det[det < RAIN_THR] = 0.0
    else:
        raise ValueError(method)
    det = np.asarray(det, dtype=np.float32)
    det[np.isnan(det)] = 0.0
    return Forecast(det, None if ens is None else ens.astype(np.float32), obs.astype(np.float32),
                    vel.astype(np.float32), time.perf_counter() - t_start, {"method": method, "motion": motion})
