---
title: "Buienradar — \"Buienradar 2 uur\" rain graph & public raintext API"
link: "https://www.buienradar.nl/overbuienradar/gratis-weerdata"
year: 2026
kind: ux
tags: [next-hour, consumer-app, point-api, text-api, netherlands]
relevance: 3
status: read
---

# Buienradar

## TL;DR
- The Netherlands' classic "rain in the next 2 hours" graph. Public raintext API: **24 lines, 5 min steps, 2 hours** for a location, each line `VVV|HH:MM` (VVV 0–255, local time). Live test (2026-12-12 ~13:25 UTC): `gpsgadget.buienradar.nl/data/raintext?lat=52.1&lon=5.1` → 24 lines `000|14:30 … 000|16:20` (CET).
- Conversion (official page): **`R [mm/h] = 10^((V − 109)/32)`**; 0 = dry, 77 → 0.1 mm/h, 255 = very heavy. Data updates every 5 min.
- Use: non-commercial only, attribution required; mobile/commercial use needs permission. Outside NL/BE: "Not found: location must be inside the Netherlands or Belgium." (tested for Girne (Kyrenia)).

## What it means for cynowcast
- **A direct template for our API output:** plain text, one time step per line, fixed-width value — ideal for ESP32/Home Assistant/shell script consumers. Adding a `/raintext?lat=..&lon=..` compatible endpoint to cynowcast (same 0–255 encoding, but **1 min steps, 60 lines**) would bring existing Buienradar clients (HA cards, MagicMirror modules) to Girne with almost no changes.
- The 0–255 logarithmic encoding ≈ dBZ-like (offset 109, scale 32) → compact and with good resolution in light rain (0.1 mm/h).
- **UX:** light/moderate/heavy bands on the graph's y axis; 60 min for us instead of 2 hours.

## Details
- The old example URL on the official page, `https://gps.buienradar.nl/getrr.php?lat=51&lon=3` → 301 (probably redirects to gpsgadget).
- Value format change: a third-party repo (github4eddy/buienradar_rain) notes that the format switched for a while to decimal/unpadded values; the live response is currently three-digit `000`.
- The JSON feed (observations) every 10 min is free with attribution + hyperlink.
- Ecosystem: lukevink/lovelace-buien-rain-card (63★), aex351/home-assistant-neerslag-card (38★), mjj4791/python-buienradar (14★, MIT), 73cirdan/MMM-rainfc (MagicMirror).

## Open questions
- Buienradar's nowcast algorithm (KNMI radar_forecast, or its own extrapolation?) has not been confirmed.
- Whether the first line is "now" or "+5 min": at test time the first line was 14:25 CET ≈ request time → it looks rounded to "now"; confirm with a few measurements.
