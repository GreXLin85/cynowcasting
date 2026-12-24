---
title: "GPM IMERG V07 (Integrated Multi-satellitE Retrievals for GPM)"
link: "https://gpm.nasa.gov/data/imerg"
year: 2023
kind: dataset
tags: [satellite-precipitation, imerg, climatology, event-catalogue, nasa-earthdata]
relevance: 2
status: read
---

# GPM IMERG

## TL;DR
- Global satellite precipitation estimate, **30 min, 0.1°** (~10 km), from 2000-06 to today (TRMM+GPM era); V07 IR-based estimates 60N–60S.
- Three runs: **Early ~4 h** latency, **Late ~12–14 h**, **Final ~2.5–3.5 months** (monthly GPCC gauge corrected, research quality).
- Access is free with a NASA Earthdata account (GES DISC HTTPS/OPeNDAP/Harmony, `earthaccess`); NASA data has no usage restrictions (attribution expected).

## What it means for cynowcast
- **The best long-history rain field for Cyprus** (since we have no radar archive): find rainy half-hours from 2000→ to build an **event catalogue**, and produce distributions (priors) of seasonality, event duration and time of rain.
- **Coarse** for nowcast verification: a 0.1° cell ≈ Girne (Kyrenia) + the Beşparmak (Kyrenia) range; 30 min average; it smears convective cells and misses coastal/orographic effects. Not used for minute-level onset verification.
- The Early run (~4 h latency) can serve as a "sanity check" in the live system (is radar completely empty while IMERG shows rain?); it is not real time.

## Details
- Products (GES DISC short names, V07): `GPM_3IMERGHHE` (Early, half-hourly), `GPM_3IMERGHHL` (Late), `GPM_3IMERGHH` (Final); daily: `GPM_3IMERGDE/DL/DF`.
- The Cyprus box (34.5–35.8N, 32.2–34.7E) ≈ 13 × 25 cells; with subsetting, each half-hourly file is in the KB range → 25 years × 17 520 steps easily < 1 GB (with subsetting).
- Example:
  ```python
  import earthaccess
  earthaccess.login()   # ~/.netrc
  res = earthaccess.search_data(short_name="GPM_3IMERGHH", version="07",
          temporal=("2019-01-01","2019-01-31"), bounding_box=(32.2,34.5,34.7,35.8))
  files = earthaccess.download(res[:10], "imerg/")   # full global HDF5 (~MB/file) – use OPeNDAP/Harmony subset if possible
  ```
- GeoTIFF Early/Late: https://jsimpsonhttps.pps.eosdis.nasa.gov/imerg/gis/ (needs PPS registration).
- Variable: `precipitation` (mm/h, calibrated), `probabilityLiquidPrecipitation`, `randomError`.

## Open questions
- Global half-hourly HDF5 file size (≈ 5–10 MB?) was not measured; work with Harmony/OPeNDAP subsets instead of full downloads.
- The NASA page contradicts itself on Final latency (2.5 vs 3.5 months).
- IMERG's bias against the AWS in Cyprus (especially Troodos/Beşparmak orography) is unknown; it should be checked against DoM AWS daily data (see the Cyprus AWS card).
