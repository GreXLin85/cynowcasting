---
title: "xradar — xarray-based radar I/O and georeferencing (openradarscience)"
link: "https://github.com/openradar/xradar"
year: 2026
kind: library
tags: [radar-io, xarray, gamic, odim, cfradial2, georeference]
relevance: 3
status: read
---

# xradar

## TL;DR
- A library that reads polar radar data as an xarray `Dataset`/`DataTree` (ODIM, GAMIC, IRIS, Rainbow, NEXRAD L2, CfRadial1/2, Furuno, Datamet, UF…) and converts it to the FM301/CfRadial2 model; the I/O base of wradlib 2.x.
- Current version **0.14.0 (2026-12-02) → `Requires-Python >=3.13`**. **The latest for Python 3.12 is 0.13.0** (our stack). wradlib 2.9.8 requires `xradar>=0.13.0` → compatible on 3.12.
- In 0.13 the `open_*_datatree` functions are "legacy" wrappers: inside they call `xr.open_datatree(file, engine=<backend>)`; the preferred API is `xr.open_dataset(..., engine="gamic", group="sweep_N")` / `xr.open_datatree(..., engine="gamic")` directly.

## What it means for cynowcast
- The ingest layer for the Cyprus GAMIC files: `engine="gamic"` (tested: `sweep_0` opened on a live LCA file, DBZH float32 (360, 2490)).
- Memory: one sweep with all moments is ~47 MB (float32); load only the variables you need with `drop_variables`/selection. Within the 4 GB RAM limit, expanding the whole volume (13 moments × 8 sweeps) to float takes ~0.4–0.5 GB.

## Details
- Verified signatures (xradar 0.13.0, introspection):
  - `xradar.io.open_gamic_datatree(filename_or_obj, **kwargs)`, `open_odim_datatree(filename_or_obj, **kwargs)` (legacy; maps `site_as_coords` → `site_coords`, `Optional` → `optional`)
  - `xradar.io.to_odim(dtree, filename, source=None, optional_how=False, compression='gzip', compression_opts=6)`
  - Other openers: `open_cfradial1_datatree, open_cfradial2_datatree, open_datamet_datatree, open_furuno_datatree, open_hpl_datatree, open_imd_datatree, open_iris_datatree, open_metek_datatree, open_nexradlevel2_datatree, open_rainbow_datatree, open_uf_datatree`
  - `xradar.georeference`: `get_x_y_z`, `get_x_y_z_tree`, `antenna_to_cartesian`, `add_crs`, `add_crs_tree`, `get_crs`, `get_earth_radius`
- GAMIC backend kwargs: `first_dim="auto"|"time"`, `reindex_coord=dict(angle=dict(start_angle=0, stop_angle=360, angle_res=1.0, direction=1))`, `fix_second_angle=False`, `site_as_coords=True`, + `xr.open_dataset` kwargs (`group="sweep_0"` by default).
- Example (partial read with HTTP range requests, tested):
  ```python
  import fsspec, xarray as xr, numpy as np
  f = fsspec.filesystem("http").open(url, block_size=256*1024, cache_type="blockcache")
  ds = xr.open_dataset(f, engine="gamic", group="sweep_1",
                       reindex_coord=dict(angle=dict(start_angle=0, stop_angle=360, angle_res=1.0, direction=1)))
  dbz = ds["DBZH"].load()            # only this moment's chunk is downloaded
  ds = ds.xradar.georeference()      # x, y, z (AEQD, radar-centered)
  ```
- Moment names: GAMIC `Zh`→`DBZH`, `UZh`→`DBTH`, `Vh`→`VRADH`, `Wh`→`WRADH`, `ZDR`, `PHIDP`, `KDP`; `SNRh` → `snrh` (not mapped).
- Time: the `time` coordinate comes from `ray_header.timestamp`; Cyprus LCA has a +2 hour error → check against the file name/`/what/date`.

## Open questions
- xradar 0.14 changes if we move to Python 3.13 (changelog not read).
- Opening the whole file over fsspec with `xr.open_datatree` reads every sweep's metadata; measure the range-read cost (one sweep measured at ≈ 4 MB).
