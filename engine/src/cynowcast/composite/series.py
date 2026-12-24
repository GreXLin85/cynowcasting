"""Arşivden kompozit zaman serisi üret ve önbelleğe al.

LCA ve PFO taramaları ~3–4 dk kaymalı. Kompozit zamanı = LCA zamanı (Girne'yi
en alçaktan gören radar). PFO ±6 dk içinde yoksa tek radar kompoziti üretilir.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.ingest.gamic import parse_name, read_volume
from cynowcast.composite.merge import composite, to_grid
from cynowcast.qc.clutter import apply_clutter_v2, apply_static_clutter, remove_speckle

PAIR_TOL = timedelta(minutes=6)
CACHE = DATA_DIR / "composites"


@dataclass
class Frame:
    time: datetime
    dbz: np.ndarray       # NaN = gözlem yok
    quality: np.ndarray
    radars: tuple[str, ...]


def list_volumes(folder: Path = DATA_DIR / "reduced") -> dict[str, list[tuple[datetime, Path]]]:
    out: dict[str, list] = {"LCA": [], "PFO": []}
    for p in folder.glob("LONGRANGE_*.h5"):
        r, t = parse_name(p)
        out[r].append((t, p))
    for r in out:
        out[r].sort()
    return out


def pairs(vols=None) -> list[tuple[datetime, Path | None, Path | None]]:
    vols = vols or list_volumes()
    res = []
    pfo = vols["PFO"]
    for t, p in vols["LCA"]:
        best = min(pfo, key=lambda x: abs(x[0] - t), default=None)
        q = best[1] if best and abs(best[0] - t) <= PAIR_TOL else None
        res.append((t, p, q))
    return res


@dataclass(frozen=True)
class Options:
    method: str = "lowest"
    clutter: bool = True
    atten: bool = False
    offset_lca: float = 0.0
    offset_pfo: float = 0.0
    radars: tuple[str, ...] = ("LCA", "PFO")
    clutter_v: int = 1      # 1: eski sabit harita; 2: dinamik dikey-süreklilik haritası (EXP-015)
    speckle: bool = False   # zayıf küçük yankı adacıklarını sil (EXP-015)
    vpr: bool = False       # dikey profil düzeltmesi (EXP-015)
    rfi: bool = False       # dış verici paraziti filtresi (EXP-021)

    def key(self) -> str:
        k = (f"{self.method}_c{int(self.clutter)}_a{int(self.atten)}_"
             f"{self.offset_lca:+.1f}_{self.offset_pfo:+.1f}_{''.join(r[0] for r in self.radars)}")
        # varsayılanlar eski önbellek anahtarlarını korur
        return k + ("_q2" if self.clutter_v == 2 else "") + ("_s" if self.speckle else "") + ("_v" if self.vpr else "") + ("_r" if self.rfi else "")


DEFAULT = Options()


def engine_options() -> Options:
    """Operasyonel kompozit ayarları (config.ENGINE); run.py ve kalibrasyon aynı kompoziti kullanır."""
    from cynowcast.config import ENGINE
    return Options(method=ENGINE["composite"], atten=ENGINE["atten"], clutter_v=ENGINE.get("clutter_v", 1),
                   speckle=ENGINE.get("speckle", False), vpr=ENGINE.get("vpr", False), rfi=ENGINE.get("rfi", False))


def build_frame(t: datetime, lca: Path | None, pfo: Path | None, opt: Options = DEFAULT,
                use_cache: bool = True) -> Frame:
    if "LCA" not in opt.radars:
        lca = None
    if "PFO" not in opt.radars:
        pfo = None
    key = f"{t:%Y%m%d%H%M%S}_{opt.key()}_{'L' if lca else ''}{'P' if pfo else ''}.npz"
    cp = CACHE / key
    if use_cache and cp.exists():
        d = np.load(cp)
        return Frame(t, d["dbz"].astype(np.float32), d["q"].astype(np.float32) / 255, tuple(d["radars"]))
    grids = []
    for p, off in ((lca, opt.offset_lca), (pfo, opt.offset_pfo)):
        if p is not None:
            moms = ("Zh", "PHIDP") if opt.atten else ("Zh",)
            vol = read_volume(p, moms + ("UZh",) if opt.rfi else moms)
            if opt.rfi:
                from cynowcast.qc.interference import clean_volume
                clean_volume(vol)
            g = to_grid(vol, atten=opt.atten, offset_db=off)
            if opt.clutter:
                (apply_clutter_v2 if opt.clutter_v == 2 else apply_static_clutter)(g)
            grids.append(g)
    if not grids:
        raise ValueError("radar yok")
    prof = None
    if opt.vpr:
        from cynowcast.qc.vpr import profile
        prof = profile(grids)
    z, q, _ = composite(grids, opt.method, vpr=prof)
    if opt.speckle:
        from cynowcast.composite.merge import DRY_DBZ
        remove_speckle(z, DRY_DBZ)
    radars = tuple(g.radar for g in grids)
    if use_cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cp, dbz=z.astype(np.float16), q=(np.clip(q, 0, 1) * 255).astype(np.uint8),
                            radars=np.array(radars))
    return Frame(t, z, q, radars)


def frames(opt: Options = DEFAULT, since: datetime | None = None, last: int | None = None) -> list[Frame]:
    ps = pairs()
    if last:
        ps = ps[-last:]
    out = []
    for t, l, p in ps:
        if since and t < since:
            continue
        out.append(build_frame(t, l, p, opt))
    return out


def dbz_to_rain(dbz: np.ndarray, a: float = 200.0, b: float = 1.6, min_dbz: float = 7.0,
                offset_db: float = 0.0) -> np.ndarray:
    """Z = a R^b → R (mm/h). NaN korunur; ham dbz < min_dbz → 0 (kuru).

    offset_db (MFB kalibrasyonu) yalnızca şiddeti ölçekler; yağış maskesi ham yansıtıcılıkta kalır.
    """
    with np.errstate(invalid="ignore"):
        r = (10 ** ((dbz + offset_db) / 10.0) / a) ** (1.0 / b)
        r = np.where(dbz < min_dbz, 0.0, r)
    return r.astype(np.float32)
