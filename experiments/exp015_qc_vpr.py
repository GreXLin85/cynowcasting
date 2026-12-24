"""EXP-015 (1/2): sahte yankı filtresi (clutter v2 + speckle) ve VPR — arşivden nokta çıkarımı.

Her LCA/PFO çifti için hacimler bir kez okunur, 4 varyant kompozit üretilir:
  A  operasyonel (sabit harita v1)          B  clutter v2
  C  v2 + speckle                           D  v2 + speckle + VPR
  E  v2 + VPR                               F  v2 + VPR + hafif speckle (≤1 piksel, tepe < 12 dBZ)
  G  v2 + hafif speckle (VPR yok)
Doğrulama noktalarında (SYNOP, Netatmo, AWS) kaydedilir:
  rmax2 : 2 km disk içinde en büyük ham R (mm/h, ofsetsiz)   rpix : pikseldeki ham R
  h     : seçilen ışının yüksekliği (A)                       rng  : en yakın radara uzaklık (km)
Çıktı: experiments/results/exp015_points.npz.  Puanlama: exp015_score.py
Kullanım (engine/ içinden, bellek sınırlı):
  systemd-run --user --scope -p MemoryMax=1500M -p MemorySwapMax=128M uv run python ../experiments/exp015_qc_vpr.py
"""
import copy
import json
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter

from cynowcast.composite.grid import GRID
from cynowcast.composite.merge import DRY_DBZ, composite, to_grid
from cynowcast.composite.series import dbz_to_rain, pairs
from cynowcast.config import DATA_DIR, ENGINE
from cynowcast.ingest.gamic import read_volume
from cynowcast.point.events import _disk
from cynowcast.qc.clutter import apply_clutter_v2, apply_static_clutter, remove_speckle
from cynowcast.qc.vpr import profile
from cynowcast.verify.ground import SYNOP_STATIONS, aws_sites

OUT = Path(__file__).resolve().parent / "results" / "exp015_points.npz"
VAR = ["A", "B", "C", "D", "E", "F", "G"]

sites = {f"synop:{k}": (v[1], v[2]) for k, v in SYNOP_STATIONS.items()}
for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
    for l in p.read_text().splitlines():
        r = json.loads(l)
        sites[f"na:{r['sid']}"] = (r["lat"], r["lon"])
sites.update({k: (v[1], v[2]) for k, v in aws_sites().items()})
ids = sorted(sites)
IJ = np.array([GRID.index(*sites[s]) for s in ids])
ok = (IJ[:, 0] >= 0) & (IJ[:, 0] < GRID.n) & (IJ[:, 1] >= 0) & (IJ[:, 1] < GRID.n)
ids, IJ = [s for s, o in zip(ids, ok) if o], IJ[ok]
RAD = {"LCA": GRID.index(34.9365, 33.5665), "PFO": GRID.index(34.7709, 32.5472)}
rng = np.min([np.hypot(IJ[:, 0] - i, IJ[:, 1] - j) for i, j in RAD.values()], axis=0) * GRID.res / 1000
print("nokta", len(ids), flush=True)

P = pairs()
done = {}
if OUT.exists():
    d = np.load(OUT, allow_pickle=True)
    if list(d["ids"]) == ids and d["rmax"].shape[0] == len(VAR):
        done = {t: k for k, t in enumerate(d["times"])}
NF = len(P)
rmax = np.full((len(VAR), NF, len(ids)), np.nan, np.float16)
rpix = rmax.copy()
hh = np.full((NF, len(ids)), np.nan, np.float16)
echo = np.zeros((len(VAR), NF), np.int32)
vprdz = np.full((NF, 4), np.nan, np.float32)  # dZ @ 2, 3, 4 km ; n_cols
times = [t.isoformat() for t, _, _ in P]
if done:
    for k, t in enumerate(times):
        if t in done:
            j = done[t]
            rmax[:, k], rpix[:, k], hh[k], echo[:, k], vprdz[k] = d["rmax"][:, j], d["rpix"][:, j], d["h"][j], d["echo"][:, j], d["vpr"][j]
todo = [k for k, t in enumerate(times) if t not in done]
print("kare", NF, "yapılacak", len(todo), flush=True)
disk = _disk(2)
t_start = time.time()
for n, k in enumerate(todo):
    t, l, p = P[k]
    try:
        base = [to_grid(read_volume(x, ("Zh",))) for x in (l, p) if x]
    except Exception as e:  # bozuk dosya
        print("atla", t, e, flush=True)
        continue
    gA = copy.deepcopy(base); [apply_static_clutter(g) for g in gA]
    gB = base; [apply_clutter_v2(g) for g in gB]
    zA, _, hA = composite(gA, ENGINE["composite"])
    zB, _, _ = composite(gB, ENGINE["composite"])
    zC = zB.copy(); remove_speckle(zC, DRY_DBZ)
    pr = profile(gB)
    zE, _, _ = composite(gB, ENGINE["composite"], vpr=pr)
    zD = zE.copy(); remove_speckle(zD, DRY_DBZ)
    zF = zE.copy(); remove_speckle(zF, DRY_DBZ, max_px=1, max_dbz=12.0)
    zG = zB.copy(); remove_speckle(zG, DRY_DBZ, max_px=1, max_dbz=12.0)
    if pr is not None:
        vprdz[k] = [*np.interp([2000, 3000, 4000], pr.h, pr.dz), pr.n_cols]
    for v, z in enumerate((zA, zB, zC, zD, zE, zF, zG)):
        r = dbz_to_rain(z, *ENGINE["zr"])
        echo[v, k] = int((np.nan_to_num(z, nan=-99) >= 7).sum())
        mf = maximum_filter(np.nan_to_num(r, nan=-1), footprint=disk)
        a = mf[IJ[:, 0], IJ[:, 1]].astype(np.float32)
        a[np.isnan(r[IJ[:, 0], IJ[:, 1]])] = np.nan
        rmax[v, k] = a
        rpix[v, k] = r[IJ[:, 0], IJ[:, 1]]
    hh[k] = hA[IJ[:, 0], IJ[:, 1]]
    if n % 25 == 0 or n == len(todo) - 1:
        el = time.time() - t_start
        print(f"{n + 1}/{len(todo)} {t:%m-%d %H:%M} {el / (n + 1):.1f} s/kare", flush=True)
        OUT.parent.mkdir(exist_ok=True)
        np.savez_compressed(OUT, ids=np.array(ids), times=np.array(times), rng=rng, rmax=rmax, rpix=rpix, h=hh, echo=echo, vpr=vprdz)
print("bitti", OUT)
