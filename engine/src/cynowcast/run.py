"""Operasyonel tahmin üretimi.

  uv run python -m cynowcast.run --once     # son taramalardan bir ürün
  uv run python -m cynowcast.run --loop     # yeni tarama geldikçe

Ürün (data/products/latest/):
  meta.json       zaman, yöntem, kalibrasyon, kırpma penceresi, öncüler
  ens.npz         ensemble (M, L, h, w) float16 mm/h + taşınmış gözlem maskesi
  now.npz         t0 yağışı + gözlem maskesi (kırpılmış)
  frames/*.png    harita kareleri (geçmiş + tahmin), bounds meta.json'da
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from cynowcast.calibration import current_offset_db, update as update_calibration
from cynowcast.composite.grid import GRID
from cynowcast.composite.series import build_frame, dbz_to_rain, engine_options, pairs
from cynowcast.config import DATA_DIR, ENGINE
from cynowcast.nowcast import blend
from cynowcast.nowcast.methods import DT_S, forecast
from cynowcast.point.events import RAIN_THR
from cynowcast.render import write_png

PRODUCTS = DATA_DIR / "products"
log = logging.getLogger("run")

# Kıbrıs + kuzey kıyısı kırpma penceresi (lat/lon) — nokta sorguları burada
CROP = {"lat": (34.45, 35.85), "lon": (32.15, 34.75)}


def crop_slices() -> tuple[slice, slice]:
    i0, j0 = GRID.index(CROP["lat"][1], CROP["lon"][0])
    i1, j1 = GRID.index(CROP["lat"][0], CROP["lon"][1])
    return slice(max(i0, 0), min(i1 + 1, GRID.n)), slice(max(j0, 0), min(j1 + 1, GRID.n))


def produce(now: datetime | None = None) -> Path:
    t_start = time.perf_counter()
    P = pairs()
    n_hist = ENGINE["n_hist"]
    if len(P) < n_hist:
        raise RuntimeError("yeterli tarama yok")
    off = current_offset_db()
    opt = engine_options()  # ofset yalnızca şiddete (ADR-005); QC/VPR: ADR-008 (EXP-015)
    hist_pairs = P[-n_hist:]
    frames = [build_frame(t, l, p, opt) for t, l, p in hist_pairs]
    # boşluk kontrolü: geçmiş seri kesikse daha kısa geçmişle devam
    ts = np.array([f.time.timestamp() for f in frames])
    gaps = np.flatnonzero(np.diff(ts) > 900)
    if gaps.size:
        frames = frames[gaps[-1] + 1:]
    t0 = frames[-1].time
    # STEPS ham (ofsetsiz) yağışla çalışır: tüm doğrulama deneyleri (EXP-005…010) böyle yapıldı ve
    # P(R ≥ 0.1) kalibrasyonu buna göre geçerli. Kalibre girişte STEPS olasılığı ~%50 şişiyordu (EXP-010).
    # MFB ofseti yalnızca şiddete: üyeler sonradan ölçeklenir, P eşiği de aynı oranda (p_thr_mm_h).
    R = np.stack([dbz_to_rain(f.dbz, *ENGINE["zr"]) for f in frames])
    cal = 10 ** (off / (10 * ENGINE["zr"][1]))
    from cynowcast.point.events import MAX_SHIFT

    # Öncüler t0'dan 60 + MAX_SHIFT dk'ya: kullanıcının "şimdi"si t0'dan ~7–17 dk sonra
    lead_min = np.arange(ENGINE["lead_step_min"], 60 + MAX_SHIFT + 1e-6, ENGINE["lead_step_min"])
    leads = list(lead_min / (DT_S / 60))
    if R.shape[0] >= 3 and np.nanmean(np.nan_to_num(R[-1]) >= 0.1) > 1e-4:
        fc = forecast(ENGINE["method"], R, leads, motion=ENGINE["motion"], n_ens=ENGINE["n_ens"], t0=t0,
                      scale=ENGINE.get("scale", 1))
    else:  # kuru alan veya kısa geçmiş: persistans (yağış yok → yağış yok, gözlem maskesi korunur)
        fc = forecast("persistence", R if R.shape[0] >= 2 else np.repeat(R, 2, axis=0), leads, t0=t0)
    ens = (fc.ens if fc.ens is not None else fc.det[None]) * cal
    sy, sx = crop_slices()
    # RainNet karması (ADR-007): yalnızca yağış varken; hata olursa saf STEPS olasılığına düşülür
    rn = None
    if ENGINE.get("blend") and fc.info["method"] != "persistence" and R.shape[0] >= 4 and blend.available():
        try:
            t_rn = time.perf_counter()
            rn = blend.rn_fields(R, lead_min)[:, sy, sx].astype(np.float16)
            log.info("rainnet %.1fs", time.perf_counter() - t_rn)
        except Exception as e:  # noqa: BLE001
            log.warning("rainnet atlandı: %s", e)
    out = PRODUCTS / f"{t0:%Y%m%d%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    extra = {"rn": rn} if rn is not None else {}
    np.savez_compressed(out / "ens.npz", ens=ens[:, :, sy, sx].astype(np.float16),
                        obs=(fc.obs[:, sy, sx] > 0.5).astype(np.uint8), **extra)
    np.savez_compressed(out / "now.npz", rain=np.nan_to_num(R[-1][sy, sx] * cal, nan=-1).astype(np.float16),
                        obs=(~np.isnan(R[-1][sy, sx])).astype(np.uint8))
    # harita kareleri: son 4 gözlem + 6 tahmin (10 dk aralık, ensemble medyanı)
    fr_dir = out / "frames"
    fr_dir.mkdir(exist_ok=True)
    frame_list = []
    for k, f in enumerate(frames[-4:]):
        name = f"obs_{k}.png"
        write_png(fr_dir / name, dbz_to_rain(f.dbz, *ENGINE["zr"], offset_db=off))
        frame_list.append({"file": name, "time": f.time.isoformat(), "kind": "obs"})
    med = np.median(ens, axis=0)
    for k, lm in enumerate(lead_min):
        if lm % 10 == 0 and lm <= 70:
            name = f"fc_{int(lm):02d}.png"
            write_png(fr_dir / name, np.where(fc.obs[k] > 0.5, med[k], np.nan))
            frame_list.append({"file": name, "time": (t0.timestamp() + lm * 60), "kind": "forecast", "lead_min": int(lm)})
    for fr in frame_list:
        if not isinstance(fr["time"], str):
            fr["time"] = datetime.fromtimestamp(fr["time"], timezone.utc).isoformat()
    x0, y0 = GRID.origin
    meta = {
        "t0": t0.isoformat(), "generated_at": datetime.now(timezone.utc).isoformat(),
        "radars": list(frames[-1].radars), "n_hist": len(frames),
        "method": fc.info["method"], "motion": fc.info["motion"], "n_ens": int(ens.shape[0]),
        "lead_min": lead_min.tolist(), "calibration_offset_db": off, "zr": ENGINE["zr"],
        "p_thr_mm_h": RAIN_THR * cal, "blend": "rainnet" if rn is not None else None,
        "grid": {"crs": "EPSG:32636", "res_m": GRID.res, "n": GRID.n, "x0": x0, "y0": y0,
                 "crop_i0": sy.start, "crop_j0": sx.start},
        "bounds_lonlat": GRID.bounds_lonlat, "frames": frame_list,
        "velocity_mean_px_per_step": [float(fc.velocity[0].mean()), float(fc.velocity[1].mean())],
        "compute_seconds": round(time.perf_counter() - t_start, 1),
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    # yer doğrulaması için nokta tahmin günlüğü (verify/ground.py); hata üretimi durdurmaz
    try:
        from cynowcast.verify.ground import log_forecasts
        n_sites = log_forecasts(meta, ens[:, :, sy, sx].astype(np.float32), fc.obs[:, sy, sx] > 0.5,
                                np.nan_to_num(R[-1][sy, sx] * cal), ~np.isnan(R[-1][sy, sx]),
                                None if rn is None else rn.astype(np.float32))
        log.info("doğrulama günlüğü: %d nokta", n_sites)
    except Exception as e:  # noqa: BLE001
        log.warning("doğrulama günlüğü atlandı: %r", e)
    latest = PRODUCTS / "latest"
    tmp = PRODUCTS / ".latest_tmp"
    if tmp.exists() or tmp.is_symlink():
        tmp.unlink()
    tmp.symlink_to(out.name)
    tmp.replace(latest)  # atomik geçiş
    _cleanup(keep=12)
    log.info("ürün %s yöntem=%s %.1fs", out.name, meta["method"], meta["compute_seconds"])
    return out


def _cleanup(keep: int) -> None:
    dirs = sorted(p for p in PRODUCTS.iterdir() if p.is_dir() and not p.is_symlink() and p.name[0].isdigit())
    for p in dirs[:-keep]:
        shutil.rmtree(p, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--loop", action="store_true")
    args = ap.parse_args()
    (DATA_DIR / "logs").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(DATA_DIR / "logs" / "run.log")])
    if not args.loop:
        produce()
        return
    (DATA_DIR / "run.pid").write_text(str(__import__("os").getpid()))
    last = None
    while True:
        try:
            P = pairs()
            key = (P[-1][0], P[-1][2]) if P else None
            if key and key != last:
                produce()
                last = key
                try:
                    cal = update_calibration()
                    log.info("kalibrasyon: n_wet=%s ofset=%s kullanımda=%s", cal.get("n_wet"),
                             cal.get("offset_db"), cal.get("used"))
                except Exception as e:  # kalibrasyon hatası üretimi durdurmasın
                    log.warning("kalibrasyon hatası: %r", e)
        except Exception as e:
            log.warning("üretim hatası: %r", e)
        time.sleep(45)


if __name__ == "__main__":
    main()
