"""Son LCA+PFO çiftinden üç kompozit yöntemini çiz."""
import glob, time, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cynowcast.ingest.gamic import read_volume
from cynowcast.composite.merge import to_grid, composite
from cynowcast.composite.grid import GRID
from cynowcast.config import GIRNE
lca = sorted(glob.glob("../data/reduced/LONGRANGE_LCA_*.h5"))[-1]; pfo = sorted(glob.glob("../data/reduced/LONGRANGE_PFO_*.h5"))[-1]
t=time.time(); grids=[to_grid(read_volume(lca)), to_grid(read_volume(pfo))]; print("to_grid %.2fs"%(time.time()-t))
i,j=GRID.index(*GIRNE)
fig,axs=plt.subplots(1,3,figsize=(20,7))
for ax,m in zip(axs,["max","lowest","quality"]):
    t=time.time(); z,q,h=composite(grids,m); dt=time.time()-t
    print(m, "%.2fs"%dt, "observed frac %.3f"%np.mean(~np.isnan(z)), ">20dBZ frac %.4f"%np.nanmean(z>20), "Girne z=%.1f h=%.0f"%(z[i,j], h[i,j]))
    zz=np.ma.masked_invalid(z); ax.set_facecolor("#ddd")
    im=ax.imshow(np.ma.masked_less(zz,5),vmin=5,vmax=55,cmap="turbo"); ax.contour(np.isnan(z),[0.5],colors="k",linewidths=0.5)
    ax.plot(j,i,"m+",ms=14,mew=2); ax.set_title(f"{m}"); ax.set_xticks([]); ax.set_yticks([])
plt.colorbar(im,ax=axs,shrink=0.7,label="dBZ"); plt.suptitle(lca.split("/")[-1]+" + "+pfo.split("/")[-1])
plt.savefig("../docs/experiments/fig/composite_now.png",dpi=65,bbox_inches="tight")
