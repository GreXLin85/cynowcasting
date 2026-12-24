---
title: "wradlib — open source library for weather radar data processing"
link: "https://github.com/wradlib/wradlib"
year: 2026
kind: library
tags: [radar-qc, clutter, beam-blockage, attenuation, compositing, zr, xarray]
relevance: 3
status: read
---

# wradlib

## TL;DR
- The standard Python library for the radar QPE chain (Heistermann, Jacobi & Pfaff 2013, HESS, https://doi.org/10.5194/hess-17-863-2013): clutter (Gabella), beam blockage (Bech 2003), attenuation (HB, Kraemer constrained, ZPHI), georef, compositing, Z-R, gauge adjustment, verification. The 2.x series is built on an xarray accessor (`ds.wrl.<modul>.<fonk>`) and xradar I/O.
- Current version **2.9.8 (2026-10-29), `Requires-Python >=3.12`**, pure Python wheel; dependencies: numpy, scipy, pyproj, matplotlib, xarray>=2026.4.0, **xradar>=0.13.0**, deprecation, packaging. **GDAL is optional** (needed for raster/DEM I/O).
- The QC + composite + Z-R core of our pipeline should be written with it.

## What it means for cynowcast
- QC: `classify.filter_gabella` + `util.despeckle`; beam blockage: `qual.beam_block_frac` + `qual.cum_beam_block_frac`; attenuation (a must at X-band): `atten.specific_attenuation_zphi` (we have PHIDP) or `atten.correct_attenuation_constrained`; composite: `comp.sweep_to_raster` + `comp.compose_weighted`; Z-R: `zr.z_to_r`.
- Since there is no RHOHV, the rho input of `classify.classify_echo_fuzzy` will be missing.

## Details
Verified signatures (wradlib 2.9.8 introspection):
```
classify.filter_gabella(obj, *, wsize=5, **kwargs)     # kwargs default: thrsnorain=0.0, tr1=6.0, n_p=6, tr2=1.3, rm_nans=True, radial=False, cartesian=False
classify.filter_gabella_a(obj, wsize, tr1, *, cartesian=False, radial=False)
classify.histo_cut(obj, *, upper_frequency=0.01, lower_frequency=0.01)
classify.classify_echo_fuzzy(dat, *, weights=None, trpz=None)
util.despeckle(data, *, n=3, copy=False)
util.half_power_radius(r, bw)
qual.beam_block_frac(th, bh, a)          # Bech et al. 2003 Eq.2; th=terrain, bh=beam height, a=half-power radius [m]
qual.cum_beam_block_frac(pbb)
atten.correct_attenuation_hb(gateset, *, coefficients=None, mode='except', thrs=59.0)   # a=1.67e-4, b=0.7, gate_length=1.0 km default
atten.correct_attenuation_constrained(gateset, *, a_max=0.000167, a_min=2.33e-05, n_a=4, b_max=0.7, b_min=0.65, n_b=6,
                                      gate_length=1.0, constraints=None, constraint_args=None, sector_thr=10)
atten.constraint_dbz(gateset, pia, thrs_dbz); atten.constraint_pia(gateset, pia, thrs_pia)
atten.specific_attenuation_zphi(phidp, dbz, alpha, b, rng=2000.0)
atten.pia_from_kdp, atten.correct_radome_attenuation_empirical
dp.phidp_kdp_vulpiani(obj, dr, *, ndespeckle=5, winlen=7, niter=2, copy=False, **kwargs)
dp.kdp_from_phidp(phidp, *, winlen=7, dr=1.0, method='lanczos_conv', **kwargs); dp.phidp_from_kdp; dp.texture; dp.unfold_phi
georef.bin_altitude(r, theta, sitealt, *, re=6371000, ke=4/3)
georef.sweep_centroids(nrays, rscale, nbins, elangle, /)
georef.spherical_to_proj(r, phi, theta, site, *, crs=None, re=None, ke=4/3)
georef.spherical_to_xyz(r, phi, theta, site, *, re=None, ke=4/3, **kwargs)
comp.sweep_to_raster(sweep, raster, **kwargs); comp.togrid(src, trg, radius, center, data, interpol, ...)
comp.compose_weighted(radargrids, qualitygrids); comp.compose_ko(radargrids, qualitygrids)
vpr.CAPPI / vpr.PseudoCAPPI / vpr.CartesianVolume(polcoords, gridcoords, *, maxrange=None, minelev=None, maxelev=None, site=None, ipclass=ipol.Idw)
zr.z_to_r(z, *, a=200.0, b=1.6)          # Marshall-Palmer default; z lineer (mm^6/m^3)
zr.z_to_r_enhanced(z, *, polar=True, shower=True)   # DWD 3-part, designed for (360,128) DX
trafo.idecibel(x), trafo.decibel(x)
io.read_gamic_hdf5(filename, *, wanted_elevations=None, wanted_moments=None)
io.get_srtm(extent, *, resolution=3, merge=True, session=None)   # NASA Earthdata token required
adjust.AdjustMultiply(obs_coords, raw_coords, *, nnear_raws=9, stat='median', mingages=5, ...)
verify.ErrorMetrics(obs, est, *, minval=None)
```
Example chain (single sweep, xarray accessor):
```python
import wradlib as wrl, numpy as np, xarray as xr
swp = xr.open_dataset(f, engine="gamic", group="sweep_1").wrl.georef.georeference()
dbz = swp.DBZH
clmap = dbz.wrl.classify.filter_gabella(wsize=5, thrsnorain=0.0, tr1=6.0, n_p=6, tr2=1.3)
dbz_c = dbz.where(~clmap)
# X-band attenuation (ZPHI; BoXPol notebook values alpha=0.28, b=0.78):
ah = wrl.atten.specific_attenuation_zphi(swp.PHIDP.where(mask), dbz_c, alpha=0.28, b=0.78, rng=2000.)
R = wrl.zr.z_to_r(wrl.trafo.idecibel(dbz_corr), a=200.0, b=1.6)
```
- Beam blockage notebook (wradlib-notebooks `notebooks/beamblockage/beamblockage.md`): `sweep_centroids` → `spherical_to_proj` → DEM → `cart_to_irregular_spline(..., order=3, prefilter=False)` → `beam_block_frac(polarvalues, alt, beamradius)` → `cum_beam_block_frac(PBB)`.
- Gotcha: when |y|>a, `beam_block_frac` raises a `sqrt`/`arcsin` NaN warning (it masks with 0/1 afterwards); make it safe with `np.nan_to_num`. In `correct_attenuation_*`, `gate_length` is in **km**; 0.1 for Cyprus.
- Gotcha: the default k–Z coefficients of `correct_attenuation_constrained` are for C-band (Kraemer & Verworn 2008); for X-band `a` should be larger → calibrate.

## Open questions
- Is the ZPHI `alpha` (A/KDP ratio) for Cyprus X-band in the 0.25–0.33 range, depending on temperature/DSD? Test stability with the 8-bit PHIDP.
- `comp.compose_weighted` memory use is not a problem for 2 radars × a 1 km grid; measure it on a 250 m grid.
