---
title: "DWD RADVOR (RV composite) & WarnWetter app"
link: "https://opendata.dwd.de/weather/radar/composite/rv/"
year: 2026
kind: project
tags: [nowcast, open-data, odim-hdf5, operational, deterministic]
relevance: 2
status: read
---

# DWD RADVOR / RV

## TL;DR
- DWD's operational radar nowcast (RADVOR) runs on the German composite, **1 km, 5 min steps, 0–120 min**; as open data, `composite_rv_YYYYMMDD_HHMM.tar` holds **25 files (+000 … +120 min)**, each in ODIM_H5/V2_3 format (~195 kB), tar ~5 MB.
- Live check (2026-12-12): the 13:20 UTC nominal product was on the server at 13:23:28 → **~3.5 min latency**, a new file every 5 min. `wn/` (reflectivity nowcast) tar ~6.7 MB, at 13:22:33.
- RV values are 5-minute accumulations (mm); converted to mm/h for charts (geodatenkatalog metadata).

## What it means for cynowcast
- **The best open data for verifying pipeline mechanics:** ODIM HDF5, 5 min cadence, real time + official nowcast output. We can run our own pysteps pipeline on DWD inputs (e.g. `composite/rs` or `hx`) and compare against RV and the later observation → a "is our code right" test, outside Cyprus but available 24/7.
- The format is in the same family (ODIM_H5) as our Cyprus DoM ODIM files → shared reading code.
- **To copy from the UX (via the HA integration):** "next 60 min" and "next 60–120 min" totals, "precipitation start/end", "peak intensity" fields; user-defined threshold alerts ("Laundry, 60 minutes ahead").

## Details
- Directory: https://opendata.dwd.de/weather/radar/composite/ → `dmax, hg, hx, hymecng, pg, rs, rv, vii, wn`.
- File name: `composite_rv_20261212_1320_030-hd5` (lead time in minutes as a suffix).
- Format document (German): RADOLAN/RADVOR Kompositformat 2.6 https://opendata.dwd.de/climate_environment/CDC/help/RADOLAN/Unterstuetzungsdokumente/RADOLAN-RADVOR-Kompositformat_2.6.pdf
- Grid size is contradictory between sources (1200×1100 vs 900×1100).
- Community product: Hoffmann77/ha-dwd-precipitation (Apache-2.0, 17★, last push 2026-12-11) pulls a point value from RV and updates a sensor every 5 min; if the location is outside the RV grid it returns an empty list.
- Licence: DWD open data (GeoNutzV, free with attribution) — the page was not read in this session, general knowledge.

## Open questions
- RV's algorithm (RADVOR advection + intensity trend?) and whether it is an ensemble should be read from the format document.
- How far ahead the WarnWetter app's radar screen forecasts, and its alert ("Regenwarnung") logic, have not been verified.
- The HDF5 `gain/offset/quantity` attribute values should be read with h5py (h5py was not available in the environment).
