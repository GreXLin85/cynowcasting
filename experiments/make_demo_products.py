"""Arayüz durum testleri için yapay ürünler: data/demo/<senaryo>/products/latest.

Gerçek son üründen kopyalanır, yalnızca Girne çevresi değiştirilir:
  rain    — ~20 dk sonra Girne'ye orta şiddette yağmur gelir, ~35 dk sürer
  stale   — veri 32 dk eski (uyarı)
  nodata  — Girne çevresinde gözlem yok
API'yi senaryoyla başlatmak: CYNOWCAST_DATA=data/demo/<senaryo> uvicorn ...
"""
import json
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from cynowcast.composite.grid import GRID
from cynowcast.config import DATA_DIR, GIRNE

SRC = (DATA_DIR / "products" / "latest").resolve()
rng = np.random.default_rng(1)


def make(name: str, age_min: float, edit=None):
    root = DATA_DIR / "demo" / name
    dst = root / "products" / "latest"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(SRC, dst)
    for link in ("cache", "dem", "manifest.jsonl"):
        p = root / link
        if not p.exists():
            p.symlink_to(DATA_DIR / link)
    meta = json.loads((dst / "meta.json").read_text())
    meta["t0"] = (datetime.now(timezone.utc) - timedelta(minutes=age_min)).isoformat(timespec="seconds")
    (dst / "meta.json").write_text(json.dumps(meta))
    if edit:
        e, n = dict(np.load(dst / "ens.npz")), dict(np.load(dst / "now.npz"))
        gi, gj = GRID.index(*GIRNE)
        i, j = gi - meta["grid"]["crop_i0"], gj - meta["grid"]["crop_j0"]
        yy, xx = np.mgrid[:n["rain"].shape[0], :n["rain"].shape[1]]
        disk = (yy - i) ** 2 + (xx - j) ** 2 <= 12 ** 2
        edit(e, n, disk, np.array(meta["lead_min"]), age_min)
        np.savez_compressed(dst / "ens.npz", **e)
        np.savez_compressed(dst / "now.npz", **n)
    print("hazır:", dst)


def rain(e, n, disk, lead, age):
    ens = e["ens"].astype(np.float32)
    for k, L in enumerate(lead):
        user_min = L - age  # kullanıcının "şimdi"sine göre dakika
        for m in range(ens.shape[0]):
            on = 18 + rng.normal(0, 3)   # üyeler arası başlangıç belirsizliği
            off = 55 + rng.normal(0, 5)
            ens[m, k][disk] = (3.0 * rng.lognormal(0, 0.4)) if on <= user_min <= off else 0.0
    e["ens"] = ens.astype(np.float16)
    e["obs"][:, disk] = 1
    n["obs"][disk] = 1
    n["rain"][disk] = 0


def nodata(e, n, disk, lead, age):
    e["obs"][:, disk] = 0
    n["obs"][disk] = 0


if __name__ == "__main__":
    make("rain", 9, rain)
    make("stale", 32)
    make("nodata", 9, nodata)
