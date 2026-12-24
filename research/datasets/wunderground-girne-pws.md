---
title: "Weather Underground amateur stations (Girne area)"
link: "https://www.wunderground.com/dashboard/pws/IKYRENIA2"
year: 2026
kind: dataset
tags: [rain-gauge, ground-truth, kyrenia, pws]
relevance: 3
status: tested
---

# Weather Underground: a live rain gauge in Girne

## TL;DR
- **There is a station with a rain gauge inside Girne (Kyrenia):** IKYRENIA2 (35.338 N 33.329 E, 18 m), ~1 km from our default location. It was live on 2026-12-16 (latest data 2 min earlier); the table has 15 min steps.
- Four more stations are listed within 8.5 km: IKAZAF2 (1.8 km), IKAZAF1 (3.9), IBELLAPA2 (4.0), IKARAV6 (8.5). Their rain gauges were **not checked**.
- **No automated access yet:** the API key is only given to those who connect a station to the network. We do not scrape the page automatically; the values below were read from the page by hand.

## What it means for cynowcast
- It closes the "no gauge in Girne" gap in `crowd-weather-stations.md` (the nearest Netatmo is 25 km away): start/end time, intensity and northern calibration.
- Access routes: (1) set up a cheap station in Girne and connect it to WU: our own gauge + the neighbours' API; (2) permission from the station owner.

## Comparison with bot alerts (local time, UTC+2; station resolution 15 min)
| Event | Bot | Station | Result |
|---|---|---|---|
| 13 Dec evening | start 19:32, update 20:06; end 22:16 | first wet record 20:34, last 22:04 | start ~15–30 min early, end good |
| 15 Dec night | start 00:58; at 01:14 "01:30'da diniyor" ("stops at 01:30") | 01:34–03:19, 36.6 mm/h at 02:34, ~20 mm by morning | **end wrong; no new alert was sent for the main downpour** |
| 15 Dec morning | 09:27, cancelled at 09:38 | no rain | false alarm |
| 15 Dec afternoon | 15:14, update 15:37; at 16:02 "beklenti kalktı" ("forecast withdrawn") | 15:49–16:19 | update good, **cancellation wrong (it was raining)** |
| 16 Dec night | started 02:57, end 03:36 | 03:04–03:34 | good |
| 16 Dec morning | 06:33 "hafif başladı" ("light rain started"), end 06:45 | 06:04–06:49, max 18.6 mm/h | ~30 min late, intensity low, end good |

## Open questions
- The station's calibration and siting are unknown.
- The WU terms of use (current version 18 December 2026) and the current API quota have not been read.
