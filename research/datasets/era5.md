---
title: "ERA5 and ERA5-Land reanalysis (ECMWF / Copernicus C3S)"
link: "https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels"
year: 2020
kind: dataset
tags: [reanalysis, climatology, event-catalogue, cds-api, copernicus]
relevance: 1
status: read
---

# ERA5 / ERA5-Land

## TL;DR
- ERA5: hourly, **0.25°** (~28 km), 1940→, daily updates with ~5 day latency (ERA5T, final after 2–3 months); GRIB/NetCDF; **CC-BY** licence.
- ERA5-Land: hourly, **0.1°** (~9 km), 1950→, land surface only (includes total_precipitation).
- Via the Copernicus Climate Data Store (CDS) API (`cdsapi`, free account + personal API key).

## What it means for cynowcast
- The rain field is too coarse for nowcasting and is a model product (not an observation) → we **do not use** it for verification.
- What it is good for: **synoptic context / event classification** (e.g. 500 hPa trough, CAPE, 700 hPa wind direction – the climatological distribution of advection speed) and helper variables for an event catalogue together with IMERG; a prior for "from which direction and at what speed do rain systems usually reach Cyprus".
- The Cyprus box is small, so a few variables × 20+ years < 1 GB.

## Details
- Example request:
  ```python
  import cdsapi
  c = cdsapi.Client()
  c.retrieve("reanalysis-era5-single-levels", {
      "product_type": ["reanalysis"], "variable": ["total_precipitation", "convective_available_potential_energy"],
      "year": ["2020"], "month": ["01"], "day": [f"{d:02d}" for d in range(1,32)],
      "time": [f"{h:02d}:00" for h in range(24)], "area": [35.8, 32.2, 34.5, 34.7],
      "data_format": "netcdf"}, "era5_cy_202001.nc")
  ```
- Pressure levels: `reanalysis-era5-pressure-levels` (u/v 700 hPa → steering flow).
- ERA5-Land: `reanalysis-era5-land` (0.1°, 1950→).

## Open questions
- Request queue times on the new CDS after 2024; large downloads should be split month by month.
