---
title: "Tomorrow.io — Weather API (minutely next-hour forecast)"
link: "https://docs.tomorrow.io/reference/weather-forecast"
year: 2026
kind: project
tags: [weather-api, minute-resolution, commercial, benchmark]
relevance: 1
status: skimmed
---

# Tomorrow.io

## TL;DR
- The forecast endpoint gives a **minute-by-minute forecast for the next 60 minutes** with its `minutely` timeline; but according to the documentation these are "minute-by-minute forecasts (for premium users)". Hourly 120 hours, daily 5 days.
- Precipitation fields: `precipitationProbability`, `rainIntensity`, `sleetIntensity`, `snowIntensity`, `freezingRainIntensity`, `rainAccumulation`…
- Free plan limits: 500 requests/day, 25/hour, 3/second (help center); HTTP 429 when exceeded.

## What it means for cynowcast
- The free plan probably has no minutely data → limited as a benchmark source for Girne (Kyrenia). Its value: a reference for field naming and response schema (the `minutely[].values.precipitationProbability` + `rainIntensity` pair — probability and intensity as separate fields). We suggest a similar split for our API output: `p_rain` (probability) and `rate_mmh` (conditional intensity/ensemble median).
- Which observations it uses for Cyprus is unknown (it claims its own satellite constellation; not verified).

## Details
- The `timesteps` parameter takes "1h", "1d"; minutely comes back as a separate timeline (doc page, 2026-12-12).
- Free plan rate limits: https://support.tomorrow.io/hc/en-us/articles/20273728362644-Free-API-Plan-Rate-Limits
- Rate limit headers only on Enterprise accounts.

## Open questions
- Whether the free plan includes `minutely` should be verified with a test call.
- Whether the minutely forecast over Cyprus is radar-based or NWP-based.
