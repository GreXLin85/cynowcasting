import sys, h5py, numpy as np
def show(path):
    f = h5py.File(path, "r")
    print("=== ", path.split("/")[-1])
    for g in ["what", "where", "how"]:
        if g in f: print(g, {k: (v.decode() if isinstance(v, bytes) else v) for k, v in f[g].attrs.items()})
    ds = sorted([k for k in f if k.startswith("dataset")], key=lambda s: int(s[7:]))
    print("n datasets", len(ds))
    for d in ds:
        w = f[d]["where"].attrs; wh = f[d]["what"].attrs
        qs = []
        for k in sorted(f[d]):
            if k.startswith("data"):
                a = f[d][k]["what"].attrs
                q = a["quantity"].decode() if isinstance(a["quantity"], bytes) else a["quantity"]
                qs.append(f"{q}[g={a['gain']:.3g},o={a['offset']:.3g}]{f[d][k]['data'].shape}{f[d][k]['data'].dtype}")
        print(d, "el=%.2f" % w["elangle"], "nbins", w["nbins"], "rscale", w["rscale"], "rstart", w.get("rstart"), "nrays", w["nrays"],
              "t", wh.get("startdate"), wh.get("starttime"), "|", " ".join(qs))
    if "how" in f["dataset1"]: print("ds1 how", dict(list(f["dataset1"]["how"].attrs.items())[:40]))
for p in sys.argv[1:]: show(p)
