---
title: "KNMI radar_forecast 2.0 — operational pySTEPS nowcast (NL)"
link: "https://dataplatform.knmi.nl/dataset/radar-forecast-2-0"
year: 2026
kind: project
tags: [pysteps, nowcast, open-data, operational, ensemble]
relevance: 2
status: skimmed
---

# KNMI radar nowcast

## TL;DR
- KNMI Data Platform `radar_forecast` 2.0: **deterministic** 5-minute rainfall totals over the Netherlands, 1×1 km, **25 steps (+0 … +120 min)**; "operational KNMI implementation of pySTEPS", initial field RTCOR-5m (5 min real-time accumulation). For mm/h, value × 12.
- Licence **CC BY 4.0**; needs an API key (KNMI Developer Portal); there is an MQTT notification service.
- There are also a 20-member experimental pySTEPS ensemble nowcast and "seamless ensemble" products (the old ensemble 1.0 ended on 2023-07-01).

## What it means for cynowcast
- **Proof that a national service runs pysteps operationally** → our approach is not a "toy".
- A second open source for validating pipeline mechanics (alternative to DWD RV); the CC BY 4.0 licence is the cleanest.
- **Event-driven design:** KNMI's MQTT notification service (instead of polling) → we poll Cyprus DoM, but triggering the nowcast internally with a "new frame arrived" event is the same pattern.
- **UX:** ha-nl-weather (106★) 2-hour nowcast chart + "precipitation expected" binary sensor → a simple yes/no + chart pair.

## Details
- Dataset page: https://dataplatform.knmi.nl/dataset/radar-forecast-2-0 (identifier `urn:xkdc:ds:nl.knmi::radar_forecast/2.0/`).
- Ensemble: https://dataplatform.knmi.nl/dataset/precipitation-nl-ensemble-nowcast-5min-1-0
- Community integration: PaulVanSchayck/ha-nl-weather (Apache-2.0, last push 2026-12-06), reduces polling with KNMI MQTT, `get_minute_forecast` service.
- Buienradar (see `buienradar.md`) is a commercial consumer product that uses KNMI radar.

## Open questions
- Has KNMI's pySTEPS configuration (optical flow method, number of cascades, extrapolation-only or S-PROG) been published?
- Actual latency (nominal time → file publication time) was not measured (needs an API key).
- How probability is shown in the KNMI app.
