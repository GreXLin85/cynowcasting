---
title: "Open-source nowcasting services & rain-alarm projects (GitHub survey)"
link: "https://github.com/pySTEPS/pysteps"
year: 2026
kind: project
tags: [pysteps, rainymotion, open-source, home-assistant, rain-alarm, tiles]
relevance: 3
status: skimmed
---

# Open-source nowcast services

## TL;DR
- Core libraries: **pySTEPS/pysteps** (596★, last push 2026-12-08, active) and **hydrogo/rainymotion** (197★, last push 2019-10-09 → no longer maintained). Example of an operational wrapper: **fmidev/fmippn-oper** (archived) / fmidev/fmippn.
- Example of an end-to-end service: **JoshuaKimsey/LibreWXR** (117★, AGPL-3.0, last push 2026-11-25) — a RainViewer v2-compatible self-hosted tile server; 60 min experimental nowcast (optical flow extrapolation + NWP blend), Dark Sky-style motion arrows, storm-cell detection, lightning (GOES GLM + MTG LI), WebSocket push, MCP server.
- "Rain alarm" style point products are mostly Home Assistant integrations: Hoffmann77/ha-dwd-precipitation (DWD RV), PaulVanSchayck/ha-nl-weather (KNMI), Buienradar cards.

## What it means for cynowcast
- The closest example architecture for our own service is LibreWXR: **pipeline process + render worker** split, memmap snapshot, atomic disk cache, "download only the new frame" optimisation, `/health` endpoint, a hook command when the nowcast finishes. The right patterns for our CPU/16 GB constraints.
- LibreWXR uses the OPERA composite in Europe (184 radars, 27 countries); since Cyprus is outside it, in Girne (Kyrenia) it probably falls back to NOAA RRQPE (satellite, 0.04°) + ECMWF IFS → this is where our local radar-based product adds value.
- The ha-dwd-precipitation entity set is a **ready checklist for our product output**: precip last 60 min / next 60 / next 60–120; intensity now; peak next 60; start & end time; "precipitation expected" boolean; user-defined threshold alerts; measured vs forecast "rain events" side by side.
- rainymotion: still useful as a comparison baseline (Dense/DenseRotation, Sparse), but Python version compatibility must be tested.

## Details
- GitHub metadata was fetched with `gh api repos/...` on 2026-12-12.
- Others found: Yuxiang-Ren-HUB/nowcast-bench (1★, evaluation framework: radar extrapolation, NWP, blend), cldt-fr/home-assistant-raintoday (MeteoGroup RainToday minute nowcast), schnebeck/nimbus-weather (Android, DWD), ladc/pysteps-prtype (precipitation type with INCA).
- A GitHub search for "pysteps nowcast operational" returned very few results → there is no mature open project that packages pysteps as a 24/7 service; a gap.
- According to the LibreWXR README, the RainViewer free tier (October 2026): max zoom 7, a single colour scheme, no satellite/forecast, PNG.

## Open questions
- Verification results for the LibreWXR nowcast have not been published; which source it falls back to in Cyprus should be checked with a test request (public server api.librewxr.net, CC-BY-4.0).
- Other national agencies using pysteps as a service (besides KNMI, FMI: RMI Belgium? BoM?) were not surveyed.
