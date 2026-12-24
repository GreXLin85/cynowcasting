---
title: "pysteps — I/O and data-model parts relevant to feeding a custom radar composite"
link: "https://github.com/pysteps/pysteps"
year: 2026
kind: library
tags: [nowcasting, io, xarray, optical-flow, verification]
relevance: 3
status: read
---

# pysteps (I/O / feeding a composite)

## TL;DR
- **pysteps 2.1.0 (PyPI, 2026-12-08), `Requires-Python >=3.11.5,<3.15`, with manylinux wheels.** In the 2.x series the API is **based on xarray.Dataset**: the importers, `to_rainrate`, `dB_transform`, `dense_lucaskanade`, `extrapolation.forecast` and `steps.forecast` all take `dataset: xr.Dataset` (not the `(R, metadata)` numpy tuple API of 1.x!).
- The way to feed our own composite into pysteps: `pysteps.xarray_helpers.convert_input_to_xarray_dataset(precip, quality, metadata, startdate=None, timestep=None)`.
- `import_odim_hdf5` is only guaranteed for OPERA and DPC composites; there is no importer for the Cyprus GAMIC polar data.

## What it means for cynowcast
- Flow: GAMIC → (xradar/wradlib QC + composite, Cartesian grid) → numpy (t, y, x) → `convert_input_to_xarray_dataset` → motion/nowcast/verification. Algorithm details are in another card (`pulkkinen-2019-pysteps.md`).
- **Time step problem:** the radar files come every ~9.3 min (irregular), and LCA/PFO are offset by ~3 min; pysteps `timestep` (s) expects a regular series → resample the composite to a fixed 10 min (or 5 min) grid; the 1 min resolution is produced inside the nowcast with the extrapolation `timesteps`.

## Details
Verified signatures (2.1.0 introspection):
```
pysteps.io.importers.import_odim_hdf5(filename, qty='RATE', fillna=nan, dtype='double', **kwargs)  -> xr.Dataset
pysteps.io.importers.import_opera_hdf5(filename, qty='RATE', fillna=nan, dtype='double')
pysteps.io.readers.read_timeseries(inputfns, importer, timestep=None, **kwargs) -> xr.Dataset | None
pysteps.io.archive.find_by_date(date, root_path, path_fmt, fn_pattern, fn_ext, timestep, num_prev_files=0, num_next_files=0, silent=False)
pysteps.utils.conversion.to_rainrate(dataset, zr_a=None, zr_b=None); to_reflectivity(dataset, zr_a=None, zr_b=None)
pysteps.utils.transformation.dB_transform(dataset, threshold=None, zerovalue=None, inverse=False) -> xr.Dataset
pysteps.utils.dimension.aggregate_fields_space(dataset, space_window, ignore_nan=False); square_domain(dataset, method='pad', inverse=False)
pysteps.motion.lucaskanade.dense_lucaskanade(dataset, lk_kwargs=None, fd_method='shitomasi', ..., dense=True, nr_std_outlier=3, k_outlier=30, size_opening=3, decl_scale=20, verbose=False)
pysteps.nowcasts.extrapolation.forecast(dataset, timesteps, extrap_method='semilagrangian', extrap_kwargs=None, measure_time=False)
pysteps.nowcasts.steps.forecast(dataset, timesteps, n_ens_members=24, n_cascade_levels=6, precip_thr=None, norain_thr=0.0, kmperpixel=None, timestep=None, ...)
pysteps.verification.detcatscores.det_cat_fct(pred, obs, thr, scores='', axis=None)
pysteps.verification.detcontscores.det_cont_fct(pred, obs, scores='', axis=None, conditioning=None, thr=0.0)
pysteps.xarray_helpers.convert_input_to_xarray_dataset(precip, quality, metadata, startdate=None, timestep=None)
```
- Metadata dictionary (importer docs): `projection` (PROJ.4), `x1, y1, x2, y2`, `xpixelsize, ypixelsize`, `cartesian_unit` ('m'/'km'), `yorigin` ('upper'/'lower'), `institution`, `unit` ('mm/h'|'mm'|'dBZ'), `transform` (None|'dB'|'Box-Cox'), `accutime` (min), `threshold`, `zerovalue`, `zr_a`, `zr_b`.
- Example:
  ```python
  from pysteps.xarray_helpers import convert_input_to_xarray_dataset
  meta = dict(projection="+proj=aeqd +lat_0=35.335 +lon_0=33.319 +ellps=WGS84 +units=m",
              x1=-150e3, y1=-150e3, x2=150e3, y2=150e3, xpixelsize=1000., ypixelsize=1000.,
              cartesian_unit="m", yorigin="upper", institution="cynowcast (DoM CY radars)",
              unit="mm/h", transform=None, accutime=0., threshold=0.1, zerovalue=0.0, zr_a=200., zr_b=1.6)
  ds = convert_input_to_xarray_dataset(R_stack, None, meta, startdate=t0, timestep=600)  # R_stack: (t, y, x)
  ds = pysteps.utils.transformation.dB_transform(ds, threshold=0.1, zerovalue=-15.0)
  ```
- Install gotcha: `opencv-python` and `netCDF4` are required dependencies; `h5py`, `pyfftw`, `rioxarray`, `scikit-image` are optional. It looks for `pystepsrc` on first import.

## Open questions
- For the 2.x xarray API, some docs/examples may still show the 1.x tuple API (Context7 and the official examples are mixed) → test the code against 2.1.0.
- How much error does `dense_lucaskanade` (last 2–3 fields) make with irregularly spaced input? Try time-weighted motion instead of resampling.
