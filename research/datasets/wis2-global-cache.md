---
title: "WMO WIS2 Global Cache – Cyprus DoM radar & SYNOP feeds (cy-dom)"
link: "https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items/urn:wmo:md:cy-dom:weather.radar"
year: 2024
kind: dataset
tags: [wis2, cyprus, radar, odim-hdf5, synop, bufr, mqtt, real-time, archive-window]
relevance: 3
status: read
---

# WIS2 Global Cache (cy-dom)

## TL;DR
- **Cyprus DoM publishes its radar volumes to WIS2** (metadata `urn:wmo:md:cy-dom:weather.radar`, 2024-10-08): two dual-pol Doppler radars, WSI `0-196-0-17602` (Eliovounos/Nata, Paphos → PFO) and `0-196-0-17608` (Rizoelia, Larnaca → LCA); files `LONGRANGE_{LCA|PFO}_YYYYMMDDHHMMSS_00.h5` — the same ODIM HDF5 as on the agromet page.
- Licence (metadata `rights`): "free and unrestricted access ... with no conditions on use", attribution requested; `wmo:dataPolicy: core`.
- NOAA's global cache S3 bucket **can be listed anonymously** and on 2026-12-12 it held a **~61-hour** window (against agromet's ~2.5 hours): 781 files, LCA 12.7 GB + PFO 16.9 GB.

## What it means for cynowcast
- **The most important finding:** we can do live ingest via WIS2 MQTT notifications + the global cache instead of scraping the agromet site (official, machine-readable, several backup sources). Files arrive at a ~9 min 20 s cadence and are in the cache ~3–9 min after scan time.
- We can fill missed hours **up to ~2.5 days back** (backfill) → resilient to outages while building up the archive in the first weeks.
- DoM SYNOP/BUFR (bulletins with LCLK headers) come through the same channel → an alternative for real-time ground observations.
- Disk: 1 day ≈ 2 × 154 files × 31–41 MB ≈ 11 GB → **we cannot keep the raw volumes**; download → process (CAPPI/rain-rate grid, a few MB) → delete the raw file.

## Details
- Discovery: WIS2 Global Discovery Catalogue (`https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items?q=cy-dom`) → 6 cy-dom records: `surface-based-observations.synop`, `.temp`, `.pilot`, `.climat`, `weather.radar`, `weather.prediction.deterministic.local` (DoM WRF-ARW).
- Radar bbox (metadata): 30.92–35.23E, 33.61–36.14N. The direct link in the metadata, the `https://www.dom.org.cy/RADAR_DATA/` directory listing, returns 403.
- Notification (MQTT, `everyone/everyone`, 8883 TLS) topic: `cache/a/wis2/cy-dom/data/core/weather/experimental/surface-based-observations/radar` — brokers: `globalbroker.meteo.fr`, `gb.wis.cma.cn`, `globalbroker.inmet.gov.br`, `wis2globalbroker.nws.noaa.gov`. In a 3-minute test subscription, 4+ cache URLs arrived for the same file:
  - `https://wis2globalcache.s3.amazonaws.com/data/cy-dom/data/core/weather/experimental/surface-based-observations/radar/<file>.h5` (NOAA, anonymous `?list-type=2` listing works)
  - `https://wis2data.kma.go.kr/data/<YYYY-MM-DD>/cache/a/wis2/cy-dom/...` (KMA)
  - `https://gc.wis.cma.cn/<YYYYMMDD>/cache/a/wis2/cy-dom/...` (CMA)
  - `https://global-cache-of-japan.s3.ap-northeast-1.amazonaws.com/wis2/data/<file>/<id>/<file>` (JMA)
  - SYNOP also from DWD: `https://wis2.dwd.de/gc_v2/cy-dom/<file>.bufr`.
- Observed cadence (NOAA S3, 2026-12-09 23:50 → 2026-12-12 13:17 UTC): LCA 388 files, median interval 9.33 min, max gap 19 min; PFO 393 files, median 9.35 min, max gap 28 min. Size LCA ~31.6 MB, PFO ~40.8 MB.
- WIS2 rule: global caches must keep core data for **at least 24 hours** (WMO Manual on WIS, Vol. II); 61 hours is NOAA's own choice, not a guarantee.
- Minimal subscriber (paho-mqtt 2.x):
  ```python
  c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.username_pw_set("everyone","everyone"); c.tls_set()
  c.on_connect = lambda c,u,f,rc,p: c.subscribe("cache/a/wis2/cy-dom/#")
  c.connect("globalbroker.meteo.fr", 8883)   # message JSON: properties.pubtime, links[].href (cache URL)
  ```

## Open questions
- The radar dataset is `experimental` in the topic → no permanence/SLA; contacting DoM (contact in the metadata: Department of Meteorology, Nicosia) could help.
- Is the NOAA S3 retention window fixed (e.g. "last 2 days + today") or variable? Track the oldest key over a few days.
- Are the files in the cache byte-identical to those on agromet (checksum comparison) – to be confirmed with stream A.
- Which stations the SYNOP bulletins include (17600, 17607, 17609 and the 0-196-0-01xxx AWS?) should be worked out by BUFR decoding.
