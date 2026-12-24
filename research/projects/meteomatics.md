---
title: "Meteomatics Weather API — 5-min precipitation & radar parameters"
link: "https://www.meteomatics.com/en/api/available-parameters/weather-parameter/precipitation/"
year: 2026
kind: project
tags: [weather-api, commercial, radar, model-mix]
relevance: 1
status: skimmed
---

# Meteomatics

## TL;DR
- Commercial API; the shortest rainfall accumulation interval is `precip_5min` (5, 10, 15, 30 min, 1–24 h). There is **no** 1-minute parameter.
- `reflectivity:dBZ` comes from "radar observations or weather models"; examples use the `now/` time for current radar and `source=mix` (multi-model blend) for forecasts.
- Probability: `prob_precip_1h`, 1 hour at the shortest.

## What it means for cynowcast
- Not a direct competitor for our minute-resolution point nowcast goal; the 5 min step and the "mix" approach (radar now + model) are inspiring: the idea of blending into NWP after 60 min (or when radar is empty).
- **To copy for API design:** embed the unit and interval in the parameter name (`precip_5min:mm`) and use an ISO-8601 time interval (`2026-12-12T13:00Z--2026-12-12T14:00Z:PT1M`). A readable schema for our point API.

## Details
- Time resolution is set in the request with an ISO 8601 period (`PT5M`, `PT15M`…). The page examples include 3-day 5-min forecasts.
- The geographic coverage of the radar/nowcast product is not on the page.

## Open questions
- Whether Meteomatics has a dedicated radar-extrapolation nowcast model, and whether it has radar data in Cyprus, has not been verified (meteomatics.com/en/nowcasting/ returned 404).
- Pricing/trial account conditions were not checked.
