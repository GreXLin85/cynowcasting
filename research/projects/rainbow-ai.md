---
title: "Rainbow.ai (Rainbow Weather) — AI nowcasting API"
link: "https://rainbow.ai/business"
year: 2026
kind: project
tags: [nowcast-api, ai-nowcasting, global, minute-resolution, commercial]
relevance: 2
status: skimmed
---

# Rainbow.ai

## TL;DR
- Commercial AI nowcast: 1×1 km, 1-minute time resolution, horizon up to 4 hours, updated every 10 minutes (business page; the hero section also contradicts this with "1-minute updates"). Claims "worldwide" coverage with radar + satellite.
- Nowcast API: `GET /nowcast/v1/precip/{longitude}/{latitude}`, API key via the `Ocp-Apim-Subscription-Key` header or the `token` query param; returns precipitation type + intensity.
- Free plan: 10 000 calls/month (shared across 3 APIs), no card needed; paid plans from $25/month. Claims to be "#1 in short-term precipitation according to weatherindex.ai" (no metric given).

## What it means for cynowcast
- A candidate **external benchmark** for Girne (Kyrenia): 10 k calls/month ≈ 1 call every 60 min × 24 × 30 = 720 calls; one call every 5 min is 8 640/month → fits in the free tier. On rainy days we can compare cynowcast vs Rainbow vs observations (AWS/radar).
- It is unknown whether they use radar or satellite only over Cyprus → take care when interpreting benchmark results.
- **To copy:** the precipitation type field (rain/snow/mix) is unimportant for Cyprus; but "1-minute step, 10 min updates" matches our goal (minute output, updates as often as the radar cadence).

## Details
- Sources: https://rainbow.ai/business , https://developer.rainbow.ai/ ("Live · Updated every 10 min"), API reference https://doc.rainbow.ai/api-ref/nowcast/ (the page renders with JS, its content could not be read with WebFetch; the endpoint information comes from a third-party apis.io profile + a search summary).
- Claims of "250 m² precision regionally by request" and "24-hour nowcast in development".
- The RainViewer founder's blog lists Rainbow Weather as RainViewer's closest alternative (https://www.rainviewer.com/blog/weather-radar-apis-2025-overview.html).

## Open questions
- Do they use radar data over Cyprus (Cyprus DoM / OPERA / Israel IMS)? Get a response for Girne with a test call (needs an API key).
- The response fields (is intensity in mm/h, is there a probability field?) should be verified from the official documentation.
- The methodology of the weatherindex.ai ranking.
