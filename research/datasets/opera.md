---
title: "EUMETNET OPERA radar composites & Open Radar Data (ORD) via MeteoGate"
link: "https://eumetnet.github.io/openradardata-documentation/1-ORD-API-overview/"
year: 2024
kind: dataset
tags: [radar-composite, europe, odim-hdf5, open-data, cc-by, meteogate]
relevance: 2
status: read
---

# OPERA / Open Radar Data

## TL;DR
- OPERA composites are now open under **CC BY 4.0**: API + MQTT + anonymous S3 (24-hour rolling cache) via MeteoGate, and a composite archive going back to 2012.
- CIRRUS composite (07/2024→): **5 min, 1 km**, Lambert Equal Area, ~3800×4400 km; products DBZH (max reflectivity), RATE (mm/h), ACRR (1 h accumulation); ODIM HDF5 + COG. ODYSSEY (2012–10/2024): 15 min, 2 km.
- **No Cyprus**: Cyprus (ISO 196) is not among the 152 radars in ORD; the easternmost radar is at ~29.8°E (FI Kesälahti); the SE corner of the domain (32N, 30E) → Cyprus (32.3–34.6°E) is outside/at the edge of the composite.

## What it means for cynowcast
- Not a data source for Cyprus. But very valuable for **pipeline mechanics**: the same ODIM HDF5 composite format, 5 min cadence, real-time anonymous access → we can test our ingest/latency/rolling-buffer code live on Europe.
- A pysteps `opera_hdf5` importer already exists (2018-08-24 example in pysteps-data).
- Single-site volumes (TH/DBZH/VRADH, ODIM HDF5) are also in the 24 h cache → we can cross-test our Cyprus polar volume processing code with other countries' volumes.

## Details
- Endpoints (ORD documentation):
  - EDR API: `https://api.meteogate.eu/eu-eumetnet-weather-radar` (`/collections/observations/locations`, `/items?platform=<WSI>&format=ODIM`); anonymous access has low limits, higher with an API key.
  - S3 24 h cache: `https://s3.r1.cloud.eumetsat.int/openradar-24h/` (backup: ECMWF object store); archive `openradar-archive-YYYYMM/` ("to be confirmed").
  - MQTT: `wss://everyone:everyone@radar-mqtt.meteogate.eu:443/ordmqtt`.
- S3 observation on 2026-12-12: country folders `2026/12/12/<CC>/...` (BE, CH, CZ, DE, DK, EE, ES, FI, FR, HR, HU, IE, IS, LT, MT, NL, NO, PL, RO, SE, SK) + `OPERA/COMP/OPERA@20261212T0005@0@DBZH.h5` (~2.2 MB; .tiff ~2.5 MB), RATE h5 ~1.4 MB, ACRR h5 ~1.7 MB (every 15 min). Daily DBZH ≈ 288 × 2.2 MB ≈ 630 MB.
- Licence: composite CC BY 4.0 (open since 18 November 2025 with the OPERA 2025b release); single-site mostly CC BY 4.0 (Météo-France: Etalab 2.0).
- Support: support.opera@eumetnet.eu. Third-party reader: NVIDIA earth2studio `data.OPERA` (CloudFerro S3 mirror, 2011-10→, 15 min).

## Open questions
- Anonymous access to and permanence of the long-term archive (openradar-archive) has not been confirmed.
- Is there a plan for Cyprus DoM to contribute data to OPERA in the future? (Cyprus is an EUMETNET member; DoM data is currently only on WIS2 — see wis2-global-cache.md.)
