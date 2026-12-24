"""EXP-019 (1/2): ölçer noktalarında polarimetrik değişkenler (Zh, ZDR, KDP, ΦDP) — arşivden çıkarım.

Her hacimde, her nokta için o radarın en alçak kullanılabilir taramasında (CBB < 0.5, h < 5 km) ±1 ışın × ±500 m pencere:
  z      ortalama ham Z (dBZ, undetect = −10)     zup  bir üst taramada aynısı
  zdr    Z > 10 dBZ kapılarında medyan ZDR        kdp  GAMIC KDP ortalaması (Z > 10)
  kfit   ±2 km ΦDP'den doğrusal eğim / 2 (°/km)   pia  ΦDP tabanlı zayıflama (dB)
Kullanım (engine/): uv run python ../experiments/exp019_polarimetric.py [süreç sayısı]
"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.composite.series import list_volumes
from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import read_volume
from cynowcast.qc.attenuation import pia_from_phidp
from cynowcast.qc.clutter import mask_v2
from cynowcast.qc.geometry import radar_lookup
from cynowcast.verify.ground import aws_sites

OUT = Path(__file__).resolve().parent / "results" / "exp019_points.npz"
VARS = ("z", "zup", "zdr", "kdp", "kfit", "pia")
sites = {"pws:girne": (35.338, 33.329)}
for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
    for l in p.read_text().splitlines():
        r = json.loads(l); sites[f"na:{r['sid']}"] = (r["lat"], r["lon"])
sites.update({k: (v[1], v[2]) for k, v in aws_sites().items()})
ids = sorted(s for s, (a, b) in sites.items() if 0 <= GRID.index(a, b)[0] < GRID.n and 0 <= GRID.index(a, b)[1] < GRID.n)


def geometry(radar):
    L = radar_lookup(radar); n = sum(1 for k in range(5) if f"r{k}" in L); g = []
    try:
        M = mask_v2(radar)
    except Exception:
        M = None
    for s in ids:
        i, j = GRID.index(*sites[s])
        k = next((k for k in range(n) if L[f"cbb{k}"][i, j] < 0.5 and L[f"h{k}"][i, j] < 5000), None)
        g.append(None if k is None else dict(k=k, az=float(L["az"][i, j]), r=float(L[f"r{k}"][i, j]), h=float(L[f"h{k}"][i, j]), cbb=float(L[f"cbb{k}"][i, j]),
                                             clut=bool(M[k][i, j]) if M is not None else False, r2=float(L[f"r{k+1}"][i, j]) if k + 1 < n else None))
    return g


def one(a):
    path, radar, G = a
    out = np.full((len(VARS), len(ids)), np.nan, np.float32)
    try:
        v = read_volume(path, ("Zh", "ZDR", "KDP", "PHIDP"))
    except Exception:
        return out
    for n, g in enumerate(G):
        if g is None or g["k"] >= len(v.sweeps):
            continue
        sw = v.sweeps[g["k"]]; N = len(sw.azimuth); st = sw.range_step
        c = int(np.argmin(np.abs((sw.azimuth - g["az"] + 180) % 360 - 180))); rays = [(c - 1) % N, c, (c + 1) % N]
        gc = int(g["r"] / st); w = max(1, int(500 / st)); wf = int(2000 / st)
        if gc + w >= sw.moments["Zh"].shape[1]:
            continue
        zr = sw.moments["Zh"][rays]; z = zr[:, max(gc - w, 0):gc + w + 1]
        out[0, n] = 10 * np.log10((10 ** (np.nan_to_num(z, nan=-10.0) / 10)).mean())
        if g["r2"] and g["k"] + 1 < len(v.sweeps):
            s2 = v.sweeps[g["k"] + 1]; c2 = int(np.argmin(np.abs((s2.azimuth - g["az"] + 180) % 360 - 180))); g2 = int(g["r2"] / s2.range_step)
            z2 = s2.moments["Zh"][[(c2 - 1) % len(s2.azimuth), c2, (c2 + 1) % len(s2.azimuth)], max(g2 - w, 0):g2 + w + 1]
            if z2.size:
                out[1, n] = 10 * np.log10((10 ** (np.nan_to_num(z2, nan=-10.0) / 10)).mean())
        wet = np.nan_to_num(z, nan=-99) > 10
        if wet.sum() >= 5:
            for vi, m in ((2, "ZDR"), (3, "KDP")):
                x = sw.moments[m][rays][:, max(gc - w, 0):gc + w + 1][wet]
                if np.isfinite(x).sum() >= 5:
                    out[vi, n] = np.nanmedian(x) if m == "ZDR" else np.nanmean(x)
        ph = sw.moments["PHIDP"][rays] * (-1 if radar == "PFO" else 1)  # PFO ΦDP işareti ters (exp019_selfcal)
        a0, a1 = max(gc - wf, 0), gc + wf + 1
        pw = np.where(np.nan_to_num(zr[:, a0:a1], nan=-99) > 10, ph[:, a0:a1], np.nan)
        x = np.broadcast_to(np.arange(pw.shape[1]) * st / 1000, pw.shape)[np.isfinite(pw)]; y = pw[np.isfinite(pw)]
        if y.size >= 0.5 * pw.size:
            y = (y - np.median(y) + 180) % 360 - 180; keep = np.abs(y) < 40
            if keep.sum() > 20:
                out[4, n] = np.polyfit(x[keep], y[keep], 1)[0] / 2
        out[5, n] = float(np.median(pia_from_phidp(zr, ph)[:, gc]))
    return out


if __name__ == "__main__":
    res = {}; vols = list_volumes(); t0 = time.time(); lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
    for radar in ("LCA", "PFO"):
        G = geometry(radar); V = vols[radar][:lim]
        with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
            X = np.stack(list(ex.map(one, [(p, radar, G) for _, p in V], chunksize=8)))
        res |= {f"{radar}_x": X, f"{radar}_t": np.array([t.timestamp() for t, _ in V]),
                f"{radar}_geo": np.array([[g["k"], g["r"], g["h"], g["cbb"], g["clut"]] if g else [np.nan] * 5 for g in G])}
        print(radar, X.shape, round(time.time() - t0), "s", flush=True)
    if lim is None:
        np.savez_compressed(OUT, ids=np.array(ids), latlon=np.array([sites[s] for s in ids]), vars=np.array(VARS), **res)
    else:
        for r in ("LCA", "PFO"):
            print(r, {v: (int(np.isfinite(res[f"{r}_x"][:, i]).sum()), np.round(np.nanpercentile(res[f"{r}_x"][:, i], [5, 50, 95]), 2).tolist()) for i, v in enumerate(VARS)})
