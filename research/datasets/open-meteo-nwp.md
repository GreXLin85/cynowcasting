---
title: "Open numerical weather prediction (NWP) data: Open-Meteo API, ECMWF Open Data (IFS/AIFS), DWD ICON-EU"
link: "https://open-meteo.com/en/docs"
year: 2026
kind: dataset
tags: [nwp, icon-eu, ecmwf, aifs, gfs, cape, freezing-level, free, api, cyprus]
relevance: 2
status: tested
---

# Open NWP data (Open-Meteo, ECMWF, DWD)

## TL;DR
- **Open-Meteo** gives point forecasts for Girne (Kyrenia) from many models through a single HTTP API; no key needed (free for non-commercial use).
  - Models that worked in the 2026-12-12 test: `icon_eu`, `icon_global`, `ecmwf_ifs025`, `gfs_seamless`, `meteofrance_arpege_europe`.
  - `ecmwf_aifs025` came back empty.
  - `best_match` returns 15-minute rainfall (`minutely_15`) and hourly CAPE and freezing level.
  - There are "Historical Forecast" and "Previous Runs" APIs for past forecasts. No need to collect an archive for experiments.
- **ECMWF Open Data:**
  - The real-time subset of IFS and AIFS is licensed CC-BY-4.0; commercial use and redistribution are free with attribution.
  - Resolution 0.25°; 0.1° for IFS has been published since 2026-10.
  - Only the last few days are kept. There is an `ecmwf-opendata` Python client.
- **DWD ICON-EU:** `opendata.dwd.de`, GRIB2 with no key, regular lat-lon grid (~7 km). According to sources the ICON-EU domain includes Cyprus; Open-Meteo `icon_eu` confirmed this. Files are kept for ~24 hours.

## What it means for cynowcast
- At 0–60 min, NWP rainfall is weaker than radar extrapolation; it is not used as a direct forecast source.
- Its real value is **environmental information**:
  - CAPE and instability: chance of convective growth
  - freezing level: bright band and intensity error at X-band
  - model rain probability
- These can be tried as features in the EXP-010 logistic blend; thanks to the Historical Forecast API they can be tested without waiting for an archive.
- A natural complement beyond 60 min (later, 2–6 hours).

## Details
- Test request:
  ```
  https://api.open-meteo.com/v1/forecast?latitude=35.335&longitude=33.319&minutely_15=precipitation&hourly=precipitation,cape,freezing_level_height&models=best_match
  ```
- At 12-12 19:30 UTC, rainfall for Girne for the next 2 hours (mm/hour):

  | Model | Rainfall |
  |---|---|
  | icon_eu | 0.0 / 0.1 |
  | ecmwf_ifs025 | 0.17 / 0.17 |
  | gfs_seamless | 2.4 / 2.0 |

  The spread between models is large; use the probability from several models, not a single model.
- Licence caution: the Open-Meteo free tier is for non-commercial use. A commercial product needs either an API subscription or direct ECMWF/DWD data (both openly licensed).

## Open questions
- EXP-013 (3 days): model rainfall hurt the blend; CAPE was positive at noise level. Retry with 20–30 rainy days.
