"""EXP-003 ön çalışması: Girne çevresinde radar/elevasyon bazında ışın engellemesi haritası."""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cynowcast.qc.geometry import radar_lookup, DEM, ELEVATIONS
from cynowcast.composite.grid import GRID
from cynowcast.config import GIRNE
dem = DEM(); i, j = GRID.index(*GIRNE)
fig, axs = plt.subplots(2, 5, figsize=(22, 9))
for a, R in enumerate(["LCA", "PFO"]):
    L = radar_lookup(R, dem=dem)
    print(R, "dist %.1f km" % (L["dist"][i, j] / 1e3))
    for k, el in enumerate(ELEVATIONS):
        w = L[f"cbb{k}"][i-5:i+6, j-5:j+6]
        print(f"  el {el:.2f}: h={L[f'h{k}'][i,j]:.0f} m CBB@Girne={L[f'cbb{k}'][i,j]:.2f} 11x11 mean={w.mean():.2f}")
        ax = axs[a, k]; im = ax.imshow(L[f"cbb{k}"], vmin=0, vmax=1, cmap="magma_r")
        ax.plot(j, i, "c+", ms=12, mew=2); ax.set_title(f"{R} {el:.1f}° CBB"); ax.set_xticks([]); ax.set_yticks([])
plt.colorbar(im, ax=axs, shrink=0.6)
plt.savefig("../docs/experiments/fig/exp003_cbb.png", dpi=70, bbox_inches="tight")
# Girne'de ilk kullanılabilir (CBB<0.5) ışın
for R in ["LCA", "PFO"]:
    L = radar_lookup(R, dem=dem)
    ks = [k for k in range(len(ELEVATIONS)) if L[f"cbb{k}"][i, j] < 0.5]
    print(R, "lowest usable at Girne:", (ELEVATIONS[ks[0]], round(float(L[f'h{ks[0]}'][i, j]))) if ks else None)
