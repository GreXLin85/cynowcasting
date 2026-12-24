---
title: "Israel Meteorological Service (IMS) – radar images & station API"
link: "https://ims.gov.il/en/radar_satellite"
year: 2024
kind: dataset
tags: [radar-image, israel, eastern-mediterranean, station-api, cross-check]
relevance: 1
status: skimmed
---

# Israel IMS

## TL;DR
- The IMS site publishes radar images as **PNG/GIF overlays** in 5–10 min steps; no official open raw radar (HDF5) data was found.
- Station data: "10 & 1-minutes data (API)" — `api.ims.gov.il` (Envista), **with a token** (registration/application); requests without a token get `401`.
- Cyprus is far from the IMS radar (~300+ km); Cyprus coverage could not be confirmed without knowing the image extent.

## What it means for cynowcast
- A theoretical "upstream" source for systems approaching Cyprus **from the east/southeast**, but rain in Cyprus usually comes with westerly/southwesterly flow → limited contribution.
- Extracting numbers from PNG overlays (colour → dBZ) is fragile and the licence is unclear. We **do not use** it; only for comparison/visual checks.

## Details
- Image list JSON: `GET https://ims.gov.il/en/radar_satellite` → `data.types.IMSRadar[]` (`IMSRadar4GIS_YYYYMMDDHHMM_0.png`, 940×940, 5 min) and `data.types.radar[]` (`radarComposite_YYYYMMDDHHMM.gif` – actually PNG, 1122×1122 RGBA, 10 min). File path: `https://ims.gov.il/sites/default/files/ims_data/map_images/<type>/<file>`.
- Observation on 2026-12-12: IMSRadar 22 frames, radar 11 frames (~1 h 45 min of history); `forecast_time` looks like local time (UTC+2), `created` looks like UTC.
- ims.gov.il does not support IPv6 (py-weatheril note) → `curl -4`.
- Community libraries: `weatheril` (radar/satellite image list), `ims-envista` (token-based station API).

## Open questions
- The geographic extent/projection of the overlay PNGs (do they include Cyprus?) is not documented.
- The claim of an IMS open data portal (data.israel-meteo-service.org) was not confirmed.
- Whether the terms of use (ims.gov.il "Terms of Use") allow redistribution – not read.
