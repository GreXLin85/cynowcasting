---
title: "RainViewer — global radar mosaic & public Weather Maps API"
link: "https://www.rainviewer.com/api.html"
year: 2026
kind: project
tags: [radar-mosaic, tiles, api, nowcast, consumer-app]
relevance: 2
status: read
---

# RainViewer

## TL;DR
- An app offering a worldwide radar mosaic + a free Weather Maps API (`https://api.rainviewer.com/public/weather-maps.json`, no key needed). Only for "personal and educational use"; attribution (link) required.
- **From 2026-01-01, nowcast radar data and satellite IR were removed**, and only one colour scheme (Universal Blue) remains (official Transition FAQ). Live check on 2026-12-12: `radar.past` = 13 frames (2 hours, 10 min steps), `radar.nowcast` = **0 frames**, `satellite.infrared` = empty.
- A third party (LibreWXR README) says the free tier has max zoom 7 and is PNG-only.

## What it means for cynowcast
- We can no longer use RainViewer as a nowcast reference/benchmark; it is only a provider of "past radar frames". This strengthens the case for our own pipeline for Cyprus.
- RainViewer has a Cyprus radar page (https://www.rainviewer.com/radars/cyprus.html) → this shows it includes the Cyprus DoM radars in its mosaic; it can be used for visual comparison (sanity check), but zoom 7 and a 10 min frame interval are coarse at the scale of Girne (Kyrenia).
- **UX to copy:** a timeline scrubber (past 2 hours + future), a playback loop, arrows/motion vectors — for us, showing the 60 min nowcast frames on the same timeline with an "observation | forecast" split.

## Details
- Transition FAQ (https://rainviewer.com/api/transition-faq.html) schedule: 2025-08-01 processed radar images + WLD world files shut down, single radar data limited to the last 6 images; 2025-09-01 composite images shut down for free users; 2025-12-31 the Weather Radar Database API shut down; 2026-01-01 nowcast + satellite IR + colour schemes other than Universal Blue shut down.
- The API page still says "past 2 hours plus nowcast frames" (outdated text); the live JSON contradicts this.
- Updates: "refreshed every 5 minutes"; no SLA, no published rate limit, the IP may be blocked for excessive use.
- Live response: `{"version":"2.0","host":"https://tilecache.rainviewer.com","radar":{"past":[13 × {time,path}],"nowcast":[]},"satellite":{"infrared":[]}}`.
- Alternative: self-hosted LibreWXR (RainViewer v2 API compatible, AGPL-3.0) — see `opensource-nowcasting-services.md`.

## Open questions
- Which radars (Nata/PFO, Rizoelia/LCA) are used for Cyprus in the RainViewer mosaic, and with what latency, has not been verified.
- Terms for commercial/high-volume use are "case-by-case".
