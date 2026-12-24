"""EXP-017: H SAF H40B (MTG FCI IR + LEO MW yağış oranı, 10 dk, ~17 dk gecikme) yer ölçerlere ve radara karşı.

Saatlik çift, aynı istasyon-saatler: G (Netatmo h1 / AWS 6×10 dk / SYNOP ww) · H40B saat ortalaması · radar ham saat ortalaması.
İslak: G ≥ 0.1 mm (SYNOP: wet). Uydu/radar algılaması: saat ortalaması ≥ eşik.
Kullanım (engine/ içinden): uv run python ../experiments/exp017_h40b.py fetch|score
"""
import io, json, sys, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import h5py
import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR

OUT = DATA_DIR / "eumetsat" / "h40b"
T0, T1 = datetime(2026, 12, 13, 21, 30), datetime(2026, 12, 16, 9, 0)
H = 35785831.0


def crop(buf: bytes) -> np.ndarray:
    from pyproj import Proj
    lon, lat = GRID.lonlat
    x, y = Proj(proj="geos", h=H, lon_0=0, sweep="y", a=6378169.0, b=6356583.8)(lon, lat)
    with h5py.File(io.BytesIO(buf)) as h:
        nx, ny = h["nx"][:], h["ny"][:]
        sx = np.sign(np.nanmedian(np.diff(nx))); sy = np.sign(np.nanmedian(np.diff(ny)))
        c = np.rint((np.asarray(x) / H - nx[0]) / ((nx[-1] - nx[0]) / (len(nx) - 1))).astype(int)
        r = np.rint((np.asarray(y) / H - ny[0]) / ((ny[-1] - ny[0]) / (len(ny) - 1))).astype(int)
        sub = h["rr"][r.min():r.max() + 1, c.min():c.max() + 1]
    v = sub[r - r.min(), c - c.min()].astype(np.float32)
    return np.where(v < 0, np.nan, v * 0.1)


def fetch():
    from cynowcast.ingest.eumetsat import _store
    OUT.mkdir(parents=True, exist_ok=True)
    s = _store()
    ts = [T0 + timedelta(minutes=10 * i) for i in range(int((T1 - T0).total_seconds() // 600) + 1)]

    def one(t):
        dst = OUT / f"{t:%Y%m%d%H%M}.npz"
        if dst.exists():
            return "var"
        try:
            p = s.get_product("EO:EUM:DAT:1086", f"W_IT-HSAF-ROME,SATELLITE,h40B_C_LIIB_{t:%Y%m%d%H%M}_PINFCI.nc")
            with p.open() as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
            n = next(x for x in z.namelist() if x.endswith(".nc"))
            np.savez_compressed(dst, rr=crop(z.read(n)))
            return "yeni"
        except Exception as e:
            return f"HATA {type(e).__name__} {str(e)[:60]}"
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, ts))
    c = defaultdict(int)
    for r in res:
        c[r] += 1
    print(dict(c))


def score():
    files = {datetime.strptime(p.stem, "%Y%m%d%H%M").replace(tzinfo=timezone.utc).timestamp(): np.load(p)["rr"] for p in sorted(OUT.glob("*.npz"))}
    rad, pos = defaultdict(list), {}
    for p in sorted((DATA_DIR / "verify/fc").glob("*.jsonl")):
        for l in p.read_text().splitlines():
            q = json.loads(l)
            pos[q["site"]] = (q["lat"], q["lon"])
            if q.get("obs_raw") is not None:
                rad[q["site"]].append((datetime.fromisoformat(q["t0"]).timestamp(), q["obs_raw"]))
    G = {}
    for p in (DATA_DIR / "netatmo").glob("*.jsonl"):
        for l in p.read_text().splitlines():
            q = json.loads(l); h = round(q["t"] / 3600)
            if q.get("h1") is not None and abs(q["t"] - h * 3600) <= 360:
                G.setdefault((f"na:{q['sid']}", h * 3600), q["h1"] >= 0.1)
    for l in (DATA_DIR / "verify/synop.jsonl").read_text().splitlines():
        q = json.loads(l)
        if q["wet"] is not None:
            G[(f"synop:{q['sid']}", int(datetime.fromisoformat(q["t"]).timestamp()))] = q["wet"]
    aws = defaultdict(dict)
    for l in (DATA_DIR / "aws/obs.jsonl").read_text().splitlines():
        w = json.loads(l); t = int(datetime.fromisoformat(w["end_utc"]).timestamp())
        for o in w["obs"]:
            if o.get("station_rain") is not None and o["station_rain"] >= 0:
                aws[f"aws:{o['station_name']}"][t] = o["station_rain"]
    for s, v in aws.items():
        for t in v:
            if t % 3600 == 0 and all(t - 600 * i in v for i in range(6)):
                G[(s, t)] = sum(v[t - 600 * i] for i in range(6)) >= 0.1
    rows = []
    for (s, t), g in G.items():
        if s not in pos:
            continue
        sat = [files[k][GRID.index(*pos[s])] for k in range(t - 3000, t + 1, 600) if k in files]
        r = [x for a, x in rad[s] if t - 3600 < a <= t]
        if len(sat) >= 5 and len(r) >= 4:
            rows.append((s.split(":")[0], pos[s][0], bool(g), float(np.nanmean(sat)), float(np.mean(r))))
    print("istasyon-saat", len(rows))
    out = {}

    def sc(y, f):
        h, m, a = int((y & f).sum()), int((y & ~f).sum()), int((~y & f).sum())
        return {"pod": round(h / max(h + m, 1), 2), "far": round(a / max(h + a, 1), 2), "csi": round(h / max(h + m + a, 1), 2), "h/m/f": [h, m, a]}
    for name, sel in (("tümü", rows), ("netatmo", [x for x in rows if x[0] == "na"]), ("aws", [x for x in rows if x[0] == "aws"]),
                      ("synop", [x for x in rows if x[0] == "synop"]), ("kuzey lat>35.18", [x for x in rows if x[1] > 35.18])):
        y = np.array([x[2] for x in sel]); sa = np.nan_to_num(np.array([x[3] for x in sel])); ra = np.array([x[4] for x in sel])
        d = {"n": len(sel), "islak": int(y.sum())}
        for thr in (0.05, 0.2, 0.5):
            d[f"uydu≥{thr}"] = sc(y, sa >= thr)
        d["radar≥0.02ham"] = sc(y, ra >= 0.02)
        d["radar VEYA uydu≥0.2"] = sc(y, (ra >= 0.02) | (sa >= 0.2))
        d["radar VE uydu≥0.05"] = sc(y, (ra >= 0.02) & (sa >= 0.05))
        out[name] = d
        print("\n" + name, d["n"], "ıslak", d["islak"])
        for k, v in d.items():
            if isinstance(v, dict):
                print(f"   {k:22s}", v)
        miss = y & (ra < 0.02)
        print("   radarın kaçırdığı ıslak saat:", int(miss.sum()), "→ uydu (≥0.2) gördü:", int((miss & (sa >= 0.2)).sum()))
    (Path(__file__).parent / "results/exp017.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


{"fetch": fetch, "score": score}[sys.argv[1]]()
