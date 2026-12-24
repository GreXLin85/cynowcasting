---
title: "Crowd-sourced weather stations: Netatmo Weathermap API, Weather Underground PWS, our own rain gauge"
link: "https://dev.netatmo.com/apidocumentation/weather"
year: 2026
kind: dataset
tags: [pws, netatmo, wunderground, rain-gauge, ground-truth, girne, crowd, free]
relevance: 3
status: in-use
---

# Crowd-sourced rain measurements

## TL;DR
- **Girne (Kyrenia) has no ground rain data at 10 min resolution:** Northern Cyprus Meteorology is hourly/daily; DoM stations are only in the south. This is the biggest gap in verification and calibration.
- **Netatmo:**
  - With a free developer account (dev.netatmo.com), `getpublicdata` returns the latest measurement of public stations inside a box. Stations with a rain module have 1-hour/24-hour rainfall.
  - Rate limits are per app and per user (forum: ~200 requests / 10 s; could not be confirmed on the official page).
  - Commercial use requires notifying Netatmo. There is a separate research programme for scientific projects.
  - Quality varies: calibration, shading, time-zone mix-ups (forum report).
- **Weather Underground PWS:** the API key is free only for those who **connect their own station to WU**. If we buy and connect a cheap station (~$100), we can also access data from nearby PWSs.
- **Our own gauge:** ESP32 + tipping-bucket rain gauge, ~$20–40. It would be the only source in Girne that can be calibrated at 1 min resolution.

## What it means for cynowcast
- The density of Netatmo/WU stations in northern Cyprus is unknown. First step: with the free Netatmo developer account, count how many rain modules are in the Girne box.
- Uses:
  - local verification (measuring POD/FAR on the ground instead of with radar)
  - local MFB calibration (instead of the stations in the south)
  - ground verification of the EXP-010 blend
- Quality control is a must: consistency with neighbouring stations, comparison with radar, zero check during dry periods.

## Cyprus inventory (2026-12-12, measured)
- A Netatmo developer account and a "cynowcast" app were opened (`read_station` scope only).
- Cyprus has **69 public stations**, and **25 of them have a rain gauge**. All update every 5–10 min.
- There is no **Netatmo** rain gauge inside Girne (Weather Underground has one: `wunderground-girne-pws.md`, 2026-12-16). The nearest Netatmo stations:

  | Place | Distance to Girne | Note |
  |---|---|---|
  | Kayalar / Orga | 25 km W | north coast |
  | Mersinlik / Akanthou | 38 km E | north coast |
  | Kaleburnu / Koma tou Gialou | 75 km | Karpaz |
  | Around Nicosia (Lefkoşa) (6 stations) | 18–25 km S | south of the Beşparmak (Kyrenia) range |
  | South (16 stations) | | around Paphos, Troodos, Limassol, Larnaca |

- Fields: `rain_live` (last measurement interval, mm), `rain_60min`, `rain_24h`, `rain_timeutc`. Resolution 0.101 mm (bucket step).

## Collection
- Service `cynowcast-netatmo`, code `engine/src/cynowcast/ingest/netatmo.py`.
- Every 5 min, only tiles with rain gauges are queried (currently 8; ~100 requests per hour). Every 6 hours all 25 tiles are scanned to find new stations.
- Fault tolerance: Netatmo often returns 503/500 (on the night of 2026-12-12/13 ~50% of rounds were wasted). Now each tile gets 3 attempts; a failed tile is skipped and the others are written.
- Written to: `data/netatmo/YYYYMMDD.jsonl`, on `/mnt/cydata`.
- Privacy: the station MAC address is not stored, only the first 12 characters of its sha1 hash.
- Credentials are in `~/.config/cynowcast/netatmo.env` (chmod 600). The access token is refreshed automatically every 3 hours and written back to the file.
- These are independent measurements, closer to the north, in addition to the DoM AWS network in the south. Uses: verification and MFB calibration.

## Open questions
- Station quality: zero drift, clogging, shading. How to check: consistency with radar and neighbouring stations; after a few rainy days a blacklist is drawn up.
- Commercial use requires notifying Netatmo; for now it is for research.
