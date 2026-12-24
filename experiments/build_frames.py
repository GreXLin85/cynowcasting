"""Tüm arşivden operasyonel ("priority") kompozit karelerini üret ve Modal için tek npz'ye yaz.

Kullanım (engine/ içinden): uv run python ../experiments/build_frames.py [workers]
Çıktı: data/modal/frames_priority.npz  (times, dbz float16, q uint8) — ofsetsiz dBZ.
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from cynowcast.composite.series import Options, build_frame, pairs
from cynowcast.config import DATA_DIR, ENGINE

OPT = Options(method=ENGINE["composite"], atten=ENGINE["atten"])


def one(p):
    t, l, f = p
    fr = build_frame(t, l, f, OPT)
    return str(t), fr.dbz.astype(np.float16), (np.clip(np.nan_to_num(fr.quality), 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    ps = pairs()
    print("pairs", len(ps), OPT.key(), flush=True)
    t0 = time.time()
    out = []
    with ProcessPoolExecutor(workers) as ex:
        for k, r in enumerate(ex.map(one, ps, chunksize=4)):
            out.append(r)
            if k % 25 == 0:
                print(f"{k}/{len(ps)} {time.time() - t0:.0f}s", flush=True)
    out.sort(key=lambda r: r[0])
    dst = DATA_DIR / "modal/frames_priority.npz"
    np.savez_compressed(dst, times=np.array([r[0] for r in out]), dbz=np.stack([r[1] for r in out]),
                        q=np.stack([r[2] for r in out]))
    print("yazıldı", dst, f"{dst.stat().st_size / 1e6:.0f} MB", f"{time.time() - t0:.0f}s")
