---
title: "New data source survey (2026-12-16)"
link: "https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items?q=cyprus"
year: 2026
kind: dataset
tags: [survey, cyprus, satellite, gnss, pws]
relevance: 3
status: tested
---

# New data source survey

| Source | What it gives | Status | Decision |
|---|---|---|---|
| Weather Underground PWS | live rainfall inside Girne (Kyrenia) | works; the API needs a station | **priority 1** → `wunderground-girne-pws.md` |
| Unused fields in the radar volume (Vh, ZDR, KDP, PHIDP; 8 elevations) | wind, drop size, heavy rain | already in the archive | **priority 2**, no download needed |
| DoM radiosonde (WIS2 TEMP, `A_IUSD01LCLK…`) | 0 °C level, humidity, wind profile | on anonymous S3, at least once a day | worth trying for VPR/melting level |
| H SAF H40B (EO:EUM:DAT:1086) | 10 min satellite rainfall, ~17 min latency | downloads with our account | **measured, weak** → EXP-017 |
| MTG Global Instability (0683) | instability indices, 10 min, ~7 min latency, ~13 MB | listed with our account | worth trying for convective growth; not tested |
| Windy open stations | PWS observations | needs a free API key | unknown whether Cyprus has open stations |
| CyMETEO/CYGMEN GNSS humidity (PWV) | precipitable water vapour | portal addresses not found | the authors also say it could not be linked directly to nowcasting; low priority |
| Mobile base station microwave links | path-averaged rainfall | needs an operator agreement | a 2013 feasibility abstract exists for Cyprus; long term |
| MTG-S1 IRS (0737, 0741) | 3D humidity/temperature | listed on the Data Store | volume is far too large; no for now |
| Kitasweather | southern stations and cameras | only southern locations seen | no value for Girne |
| ThingSpeak 714599 (Nicosia (Lefkoşa)) | rainfall | dead since 2021 | dropped |
| Sensor.Community | 2 stations within 90 km | no rainfall | dropped |
| DoM WRF (WIS2) | external forecast | open | user decision: external forecasts are not shown |
| MGM web (Northern Cyprus/Girne) | current conditions | Ankara opened instead of Northern Cyprus | no Northern Cyprus station found |

Sources: H SAF news (hsaf.meteoam.it/latest/news), Windy documentation (stations.windy.com/docs),
GNSS study (doi 10.3389/frsip.2025.1622256), microwave abstract (EGU2013-7743).
