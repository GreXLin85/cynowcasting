"""Geriye dönük test (hindcast) düzeneği — EXP-003/005/006/008/009.

Her t0 için geçmiş kareler → yöntem → 1..L adım öncü tahmin; gözlenen
kompozitle karşılaştır. Yalnızca hem gerçekte gözlenmiş hem de taşınmış
gözlem maskesi > 0.5 olan pikseller puanlanır ("veri yok" puanlanmaz).
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass

import numpy as np
from scipy.ndimage import uniform_filter

from cynowcast.composite.series import Frame, dbz_to_rain
from cynowcast.nowcast.methods import forecast, _motion
from cynowcast.nowcast.pysteps_io import db, to_dataset
from cynowcast.nowcast.methods import DT_S

THRS = (0.1, 1.0, 5.0)
FSS_SCALES = (1, 5, 11, 21)


def contingency(f: np.ndarray, o: np.ndarray, thr: float):
    fb, ob = f >= thr, o >= thr
    return int((fb & ob).sum()), int((fb & ~ob).sum()), int((~fb & ob).sum())


def fss_sums(f: np.ndarray, o: np.ndarray, m: np.ndarray, thr: float, scale: int):
    """Roberts & Lean (2008); maske dışı 0 sayılır, toplamlar birikimli."""
    fb = ((f >= thr) & m).astype(np.float32)
    ob = ((o >= thr) & m).astype(np.float32)
    if scale > 1:
        fb, ob = uniform_filter(fb, scale, mode="constant"), uniform_filter(ob, scale, mode="constant")
    return float(((fb - ob) ** 2).sum()), float((fb**2).sum() + (ob**2).sum())


def crps_ens(ens: np.ndarray, obs: np.ndarray) -> float:
    """Gneiting & Raftery (2007) — ensemble CRPS, piksel ortalaması. ens (M, N)."""
    m = ens.shape[0]
    t1 = np.abs(ens - obs[None]).mean(axis=0)
    es = np.sort(ens, axis=0)
    i = np.arange(1, m + 1)[:, None]
    t2 = (2 * ((2 * i - m - 1) * es).sum(axis=0)) / (m * m) / 2  # E|X-X'|/2
    return float((t1 - t2).mean())


@dataclass
class Case:
    t0: object
    hist: np.ndarray     # (T, ny, nx) mm/h
    truth: np.ndarray    # (L, ny, nx) mm/h (NaN = gözlem yok)


def case_indices(frames: list[Frame], n_hist: int = 4, n_lead: int = 6, min_wet: float = 0.002,
                 max_gap_s: float = 900, max_cases: int | None = None) -> list[int]:
    """Uygun t0 indeksleri (boşluksuz pencere, ıslak başlangıç); max_cases ile eşit aralıklı alt örnek."""
    ts = [f.time.timestamp() for f in frames]
    idx = []
    for i in range(n_hist - 1, len(frames) - n_lead):
        if np.max(np.diff(ts[i - n_hist + 1: i + n_lead + 1])) > max_gap_s:
            continue  # boşluklu seri
        if np.nanmean(np.nan_to_num(dbz_to_rain(frames[i].dbz)) >= 0.1) < min_wet:
            continue  # kuru başlangıç: test bilgisiz
        idx.append(i)
    if max_cases and len(idx) > max_cases:
        idx = [idx[k] for k in np.linspace(0, len(idx) - 1, max_cases).round().astype(int)]
    return idx


def make_cases(frames: list[Frame], n_hist: int = 4, n_lead: int = 6, min_wet: float = 0.002,
               max_gap_s: float = 900, max_cases: int | None = None, idx: list[int] | None = None) -> list[Case]:
    if idx is None:
        idx = case_indices(frames, n_hist, n_lead, min_wet, max_gap_s, max_cases)
    R = lambda a, b: np.stack([dbz_to_rain(f.dbz) for f in frames[a:b]])
    return [Case(frames[i].time, R(i - n_hist + 1, i + 1), R(i + 1, i + n_lead + 1)) for i in idx]


def onset_scores(det: np.ndarray, truth: np.ndarray, r0: np.ndarray, valid: np.ndarray, thr: float = 0.1):
    """Piksel-düzeyi başlangıç: t0'da kuru & gözlenmiş pikseller.

    Dönüş: dict (n_obs_onset, n_hit, sum_abs_err_steps, n_false_onset, n_dry_pixels)
    hit = tahmin başlangıcı gözleme ±1 adım içinde.
    """
    dry0 = (np.nan_to_num(r0, nan=np.inf) < thr) & valid.all(axis=0)
    L = truth.shape[0]
    tw = np.nan_to_num(truth) >= thr
    fw = det >= thr
    big = L + 5
    o_on = np.where(tw.any(axis=0), tw.argmax(axis=0), big)
    f_on = np.where(fw.any(axis=0), fw.argmax(axis=0), big)
    obs_on = dry0 & (o_on < big)
    hit = obs_on & (f_on < big) & (np.abs(f_on - o_on) <= 1)
    err = np.abs(f_on - o_on)[obs_on & (f_on < big)]
    false_on = dry0 & (o_on == big) & (f_on < big)
    return {"n_obs_onset": int(obs_on.sum()), "n_hit": int(hit.sum()), "sum_abs_err": float(err.sum()),
            "n_err": int(err.size), "n_false_onset": int(false_on.sum()), "n_dry": int(dry0.sum())}


def new_acc(L: int) -> dict:
    return {"cont": np.zeros((L, len(THRS), 3)), "fss": np.zeros((L, len(FSS_SCALES), 2)),
            "mae": np.zeros((L, 2)), "crps": [], "brier": np.zeros((L, 2)), "seconds": [], "onset": {}}


def add_case(acc: dict, fc, c: Case, region: np.ndarray | None = None) -> None:
    """Tek vakanın skorlarını biriktir. fc: det (L,ny,nx), ens (M,L,ny,nx)|None, obs (L,ny,nx), seconds."""
    L = c.truth.shape[0]
    acc["seconds"].append(fc.seconds)
    valid = (~np.isnan(c.truth)) & (fc.obs > 0.5)
    if region is not None:  # ör. Girne çevresi — yalnızca bu bölge puanlanır
        valid &= region[None]
    for k in range(L):
        m = valid[k]
        f, o = fc.det[k], np.nan_to_num(c.truth[k])
        for j, thr in enumerate(THRS):
            acc["cont"][k, j] += contingency(f[m], o[m], thr)
        for j, s in enumerate(FSS_SCALES):
            acc["fss"][k, j] += fss_sums(f, o, m, 1.0, s)
        wet = m & ((f >= 0.1) | (o >= 0.1))
        acc["mae"][k] += (np.abs(f[wet] - o[wet]).sum(), wet.sum())
        if fc.ens is not None:
            sub = np.flatnonzero(wet)[::7]
            if sub.size:
                e = fc.ens[:, k].reshape(fc.ens.shape[0], -1)[:, sub]
                acc["crps"].append((k, crps_ens(e, o.ravel()[sub]), sub.size))
            p = (fc.ens[:, k] >= 0.1).mean(axis=0)
            acc["brier"][k] += (((p - (o >= 0.1)) ** 2)[m].sum(), m.sum())
    on = onset_scores(fc.det, c.truth, c.hist[-1], valid)
    for key, v in on.items():
        acc["onset"][key] = acc["onset"].get(key, 0) + v


def merge(accs: list[dict]) -> dict:
    out = new_acc(accs[0]["cont"].shape[0])
    for a in accs:
        for k in ("cont", "fss", "mae", "brier"):
            out[k] += a[k]
        out["crps"] += a["crps"]
        out["seconds"] += a["seconds"]
        for key, v in a["onset"].items():
            out["onset"][key] = out["onset"].get(key, 0) + v
        if a.get("errors"):
            out.setdefault("errors", []).extend(a["errors"])
    return out


def accumulate(cases: list[Case], method: str = "extrap", motion: str = "LK", n_ens: int = 10, leads=None,
               scale: int = 1, predict=None, region: np.ndarray | None = None) -> dict:
    """predict: isteğe bağlı callable(hist, leads) → Forecast (ör. ML modeli)."""
    L = cases[0].truth.shape[0]
    leads = leads or list(range(1, L + 1))
    acc = new_acc(L)
    for c in cases:
        try:
            fc = predict(c.hist, leads) if predict else forecast(method, c.hist, leads, motion=motion,
                                                                  n_ens=n_ens, scale=scale)
        except Exception as e:  # yöntem hatası: vakayı atla ama kaydet
            acc.setdefault("errors", []).append(f"{c.t0}: {e!r}"[:200])
            continue
        add_case(acc, fc, c, region)
    return acc


def run(cases: list[Case], method: str, motion: str = "LK", n_ens: int = 10, leads=None, scale: int = 1,
        predict=None, region: np.ndarray | None = None) -> dict:
    return summarize(accumulate(cases, method, motion, n_ens, leads, scale, predict, region), cases[0].truth.shape[0])


def summarize(acc: dict, L: int) -> dict:
    out = {"lead_min": [round((k + 1) * DT_S / 60, 1) for k in range(L)]}
    for j, thr in enumerate(THRS):
        h, f, mi = acc["cont"][:, j, 0], acc["cont"][:, j, 1], acc["cont"][:, j, 2]
        with np.errstate(invalid="ignore", divide="ignore"):
            out[f"csi_{thr}"] = np.round(h / (h + f + mi), 3).tolist()
            out[f"pod_{thr}"] = np.round(h / (h + mi), 3).tolist()
            out[f"far_{thr}"] = np.round(f / (h + f), 3).tolist()
    for j, s in enumerate(FSS_SCALES):
        num, den = acc["fss"][:, j, 0], acc["fss"][:, j, 1]
        with np.errstate(invalid="ignore", divide="ignore"):
            out[f"fss1_{s}km"] = np.round(1 - num / den, 3).tolist()
    with np.errstate(invalid="ignore", divide="ignore"):
        out["mae_wet"] = np.round(acc["mae"][:, 0] / acc["mae"][:, 1], 3).tolist()
        if acc["brier"][:, 1].sum():
            out["brier_0.1"] = np.round(acc["brier"][:, 0] / acc["brier"][:, 1], 4).tolist()
    if acc["crps"]:
        crps = np.zeros((L, 2))
        for k, v, n in acc["crps"]:
            crps[k] += (v * n, n)
        out["crps_wet"] = np.round(crps[:, 0] / np.maximum(crps[:, 1], 1), 3).tolist()
    o = acc["onset"]
    if o:
        out["onset_hit_rate"] = round(o["n_hit"] / max(o["n_obs_onset"], 1), 3)
        out["onset_mae_steps"] = round(o["sum_abs_err"] / max(o["n_err"], 1), 3)
        out["onset_false_rate"] = round(o["n_false_onset"] / max(o["n_dry"], 1), 4)
        out["onset_n"] = o["n_obs_onset"]
    out["sec_mean"] = round(float(np.mean(acc["seconds"])), 1) if acc["seconds"] else None
    out["n_cases"] = len(acc["seconds"])
    if acc.get("errors"):
        out["errors"] = acc["errors"][:3]
    return out


def table(results: dict[str, dict], keys=("csi_1.0", "fss1_11km", "mae_wet")) -> str:
    """Markdown tablo: satır = yöntem, sütun = metrik@öncü (10/30/56 dk)."""
    idx = [0, 2, 5]
    hdr = ["yöntem"] + [f"{k}@{lm}" for k in keys for lm in ("9", "28", "56")] + ["onset hit", "onset MAE (adım)", "yanlış başlangıç", "s/vaka", "n"]
    lines = ["| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    for name, r in results.items():
        row = [name]
        for k in keys:
            v = r.get(k)
            row += [("–" if v is None or len(v) <= i or v[i] != v[i] else f"{v[i]:.3f}") for i in idx]
        row += [str(r.get("onset_hit_rate")), str(r.get("onset_mae_steps")), str(r.get("onset_false_rate")),
                str(r.get("sec_mean")), str(r.get("n_cases"))]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def save(results: dict, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=1, default=str))
