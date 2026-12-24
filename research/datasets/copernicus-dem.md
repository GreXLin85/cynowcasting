---
title: "Copernicus DEM GLO-30 / GLO-90 (AWS Open Data) + SRTM alternative"
link: "https://registry.opendata.aws/copernicus-dem/"
year: 2021
kind: dataset
tags: [dem, beam-blockage, terrain, cyprus]
relevance: 3
status: read
---

# Copernicus DEM (for Cyprus beam blockage)

## TL;DR
- Copernicus GLO-30 (1 arcsec) and GLO-90 (3 arcsec) can be downloaded from AWS S3 as COG GeoTIFF **without authentication**. Cyprus is 6 tiles: N34/N35 × E032/E033/E034.
- It is a **DSM** (includes buildings and vegetation), with heights relative to the EGM2008 geoid → slightly pessimistic for radar beam blockage (buildings and trees look like blockage).
- Alternative SRTM: wradlib `io.get_srtm` now requires a **NASA Earthdata bearer token** (`WRADLIB_EARTHDATA_BEARER_TOKEN`).

## What it means for cynowcast
- PBB/CBB maps (each radar × each elevation) are a one-time precomputation, with wradlib `qual.beam_block_frac` + `qual.cum_beam_block_frac` (see `wradlib.md`, `bech-2003-beam-blockage.md`).
- In this study we did a quick profile calculation with GLO-90 (results in `cyprus-dom-radars.md`): LCA 0.5 deg towards Girne (Kyrenia) CBB≈0.96, 1.36 deg ≈0.03; PFO 0.5 deg = 1.0, 1.36 deg ≈0.51.

## Details
- URL template:
  ```
  GLO-30: https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E033_00_DEM/Copernicus_DSM_COG_10_N35_00_E033_00_DEM.tif
  GLO-90: https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_N35_00_E033_00_DEM/Copernicus_DSM_COG_30_N35_00_E033_00_DEM.tif
  ```
- Measured sizes (GLO-30, Content-Length): N34E032 10.1 MB, N34E033 8.6 MB, N34E034 0.2 MB, N35E032 5.7 MB, N35E033 16.5 MB, N35E034 3.0 MB (total ≈ 44 MB). GLO-90: N35E033 2.0 MB, the others < 1.3 MB. **Note:** the project rule forbids downloads >5 MB, so only GLO-90 was used here. GLO-30 will need to be downloaded when the pipeline is set up (COG window reads with rasterio are also possible).
- Reading (wradlib without GDAL; with rasterio):
  ```python
  import rasterio, glob
  from rasterio.merge import merge
  dem, transform = merge([rasterio.open(p) for p in glob.glob("dem/*.tif")])
  ```
  The wradlib notebook path `wrl.io.open_raster` + `wrl.georef.extract_raster_dataset(ds, nodata=-32768.0)` + `wrl.ipol.cart_to_irregular_spline(rastercoords, rastervalues, polcoords, order=3, prefilter=False)` → **requires GDAL (osgeo)** (not a required dependency of wradlib; it has no pip wheel, conda-forge is recommended).
- Radar altitude consistency: in the DSM the LCA site is 121 m (file `height=100`, WRD 117+15 m tower), the PFO site is 360 m (file 392 m). If the antenna height is below the surrounding DSM, a near-range PBB=1 artefact appears → exclude the first ~2 km or correct the antenna height with the WRD tower information.

## Open questions
- Does using a DTM (e.g. FABDEM) instead of a DSM change the LCA 0.5 deg blockage (289 m at 9.4 km)?
- How much does anomalous propagation (winter ducting over the sea) shift PBB? Bech 2003: a 1 dB deviation from standard conditions < 10% of the time (Barcelona).
