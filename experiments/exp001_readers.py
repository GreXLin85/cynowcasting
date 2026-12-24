"""EXP-001: GAMIC okuyucu kıyası — h5py (kendi) vs xradar vs wradlib."""
import time, tracemalloc, glob, numpy as np, xarray as xr
from cynowcast.ingest.gamic import read_volume
f = sorted(glob.glob("../data/reduced/LONGRANGE_LCA_*.h5"))[-1]
def bench(fn, n=3):
    ts=[]; tracemalloc.start()
    for _ in range(n):
        t=time.perf_counter(); r=fn(); ts.append(time.perf_counter()-t)
    peak=tracemalloc.get_traced_memory()[1]/1e6; tracemalloc.stop(); return r, min(ts), peak
own, t1, m1 = bench(lambda: read_volume(f, ("Zh","KDP","ZDR"), 5))
def xr_read():
    dt = xr.open_datatree(f, engine="gamic")
    return [dt[f"sweep_{i}"].dataset[["DBZH","KDP","ZDR"]].load() for i in range(5)]
xs, t2, m2 = bench(xr_read)
import wradlib as wrl
def wrl_read():
    return wrl.io.read_gamic_hdf5(f)
try:
    _, t3, m3 = bench(wrl_read)
except Exception as e:
    t3, m3 = float("nan"), float("nan"); print("wradlib read_gamic_hdf5 hata:", e)
diff = []
for i in range(5):
    a = own.sweeps[i].moments["Zh"]; b = xs[i].DBZH.values
    diff.append(np.nanmax(np.abs(a-b)))
    assert np.array_equal(np.isnan(a), np.isnan(b)), "nan maskesi farklı"
    az_diff = np.max(np.abs(((own.sweeps[i].azimuth - xs[i].azimuth.values)+180)%360-180))
print("file", f.split("/")[-1])
print("max |own-xradar| DBZH per sweep:", [f"{d:.4f}" for d in diff], "az diff max %.3f°"%az_diff)
print(f"| h5py (cynowcast.ingest.gamic) | {t1:.2f} s | {m1:.0f} MB |")
print(f"| xradar engine=gamic | {t2:.2f} s | {m2:.0f} MB |")
print(f"| wradlib read_gamic_hdf5 | {t3:.2f} s | {m3:.0f} MB |")
