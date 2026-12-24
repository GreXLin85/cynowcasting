---
title: "Apple Weather — Next-Hour Precipitation"
link: "https://support.apple.com/en-gb/105038"
year: 2026
kind: ux
tags: [next-hour, consumer-app, push-notification, feature-availability]
relevance: 2
status: skimmed
---

# Apple Weather next-hour precipitation

## TL;DR
- Dark Sky's legacy: a location-specific, minute-by-minute rain chart for the next hour + "rain starting/stopping" notifications.
- According to the Apple support page (read on 2026-12-12), next-hour precipitation forecasts, notifications and maps exist only in **Australia, Ireland, Japan, United Kingdom, United States**. **Cyprus/Turkey/Greece are not on the list** → this feature gap exists in Cyprus.
- As a data source it only says "national weather services"; no provider names are given per country.

## What it means for cynowcast
- It confirms the market gap: an iPhone user in Girne (Kyrenia) does not see next-hour rain in Apple Weather. That is exactly cynowcast's core value.
- **UX to copy:** a one-line summary + a 60-minute intensity bar/area (x: minutes, y: light/moderate/heavy categories, not mm/h numbers) + start/end notification. A categorical axis avoids showing an uncertain mm/h value as a number.
- Saying "feature not available" outside coverage (instead of showing wrong data) is a good principle: if radar coverage/data latency is bad, we should also hide the nowcast and say "no data" (like the MET Norway `radar_coverage` field, see `yr-met-norway-nowcast.md`).

## Details
- The feature started in the US with iOS 14; UK & Ireland 2021 (MacRumors 2021-02-01), Australia 2023 (MacRumors 2023-07-02). Japan was added later (it is on the support page list).
- Support page (en-gb/105038) text: "Next-hour precipitation forecasts and precipitation notifications are available for Australia, Ireland, Japan, the United Kingdom and the United States."
- The user has to turn notifications on (an iMore article says they are off by default; https://imore.com/iphone/your-iphones-weather-app-has-a-hidden-setting-that-tells-you-exactly-when-its-going-to-rain-its-off-by-default-so-dont-assume-youre-using-it).
- The WeatherKit REST API is known to have a `forecastNextHour` dataset (not verified in this session) — the same country restriction should apply.

## Open questions
- Which algorithm Apple uses for next-hour (Dark Sky optical flow, or the national service's nowcast) is not public.
- How probability is shown in the UI (e.g. colour opacity, the word "possible") should be verified from a screenshot.
- The WeatherKit `forecastNextHour` fields (precipitationChance, precipitationIntensity, minute steps) were not verified.
