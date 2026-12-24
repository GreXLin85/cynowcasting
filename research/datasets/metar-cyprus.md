---
title: "Cyprus airport METAR/SPECI reports (aviationweather.gov API)"
link: "https://aviationweather.gov/data/api/"
year: 2026
kind: dataset
tags: [metar, present-weather, thunderstorm, cb, ground-truth, free, api, cyprus]
relevance: 2
status: tested
---

# METAR (LCPH, LCLK; LCEN on OGIMET)

## TL;DR
- `aviationweather.gov/api/data/metar?ids=LCPH,LCLK&hours=2&format=raw`: no key, free, a report every 30 min (+ SPECI).
- In the 2026-12-12 test, Paphos (LCPH) and Larnaca (LCLK) came through. **Ercan (LCEN) and Akrotiri (LCRA) are not in this API.** The LCEN METAR can be obtained via OGIMET (see `ogimet-synop.md`).
- Content:
  - present weather: RA, SHRA, TS
  - cloud type: CB, TCU
  - remote observation notes such as "CB TO W"

  Example: `LCPH 121900Z ... FEW030TCU SCT031 FEW035CB ... RMK CB TO NW`.

## What it means for cynowcast
- Independent point verification of "is it raining / is there thunder": a human/sensor observation outside the radar. Few points, but free and reliable.
- CB/TCU notes could be a signal to lower confidence or add a "thundery" wording in convective situations.
- The airport closest to Girne (Kyrenia) is Ercan (~25 km), and it is only on OGIMET.

## Details
- Time resolution 30 min; no rainfall amount, only yes/no and an intensity qualifier (-/+).
