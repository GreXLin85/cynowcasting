---
title: "MET Norway Nowcast API 2.0 (api.met.no) & Yr 90-minute nowcast"
link: "https://api.met.no/weatherapi/nowcast/2.0/documentation"
year: 2026
kind: project
tags: [point-api, nowcast, open-data, radar-coverage, nordic]
relevance: 3
status: read
---

# Yr / MET Norway nowcast

## TL;DR
- Open point API: `GET https://api.met.no/weatherapi/nowcast/2.0/complete?lat=..&lon=..` (GeoJSON), 2-hour forecast, **updated every 5 min**, User-Agent required (missing/banned UA → 403).
- Live test (2026-12-12): Oslo → 23 time steps (13:20Z → 15:10Z, **5 min steps**); the first step has `instant.details` (air_temperature, precipitation_rate mm/h, relative_humidity, wind…) + `next_1_hours.summary.symbol_code`, later steps only `precipitation_rate`; `meta.radar_coverage = "ok"`.
- **Girne (Kyrenia) (35.34, 33.32) → HTTP 422**: "Nowcast is only available for the Nordic area" → cannot be used for Cyprus.

## What it means for cynowcast
- **The best open example for an API schema:** `meta.updated_at`, `meta.units`, `meta.radar_coverage` + `timeseries[{time, data.instant.details.precipitation_rate}]`. The cynowcast point API could copy this exactly (compatibility with Yr clients and the HA met.no integration).
- **The `radar_coverage` field should be copied:** values `ok` / `temporarily unavailable` (radar down) / `no coverage` (out of range or topographic blockage). For us: Cyprus DoM file delayed >15 min → `temporarily unavailable`; if there is beam blockage because Girne lies north of the Beşparmak (Kyrenia) range → flag it clearly.
- **UX (Yr):** a "Precipitation expected next 90 minutes" summary sentence + text in 30-minute blocks + a chart marked every 15 min; outside coverage the nowcast is not shown at all.

## Details
- Documentation: coverage Norway, Sweden, Finland, Denmark; `/complete.json` temperature over the whole MEPS area; `/classic.xml` legacy. 2026-09-07 changelog: `apparent_air_temperature` added.
- Yr help article (https://hjelp.yr.no/hc/en-us/articles/209295525): nowcast 90 min, from radar images; "updated every 7.5 minutes" (old article; the API documentation says 5 min). Not computed behind mountains/at remote points; not shown at surrounding locations while a radar is under maintenance.
- Examples of banned UAs: okhttp, Dalvik, fhttp, Java.

## Open questions
- The nowcast algorithm (the documentation mentions the name "FORTI", with no explanation) and whether it includes an ensemble/probability.
- The licence (MET Norway is usually CC BY 4.0 / NLOD) was not read from the Terms page in this session.
