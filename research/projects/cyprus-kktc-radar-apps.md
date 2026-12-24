---
title: "Existing Cyprus / Northern Cyprus radar & weather apps and sites"
link: "https://agromet.dom.org.cy/stations_data/radar"
year: 2026
kind: project
tags: [cyprus, kktc, radar-images, competitor, local]
relevance: 3
status: read
---

# Existing radar products in Cyprus/Northern Cyprus

## TL;DR
- **Nobody offers a point-based, minute-level nowcast for Cyprus** (no official or third-party product found in this session). What exists: static radar images (Cyprus DoM, Northern Cyprus Meteorology, MGM), the KitasWeather app (claims "nowcasting" but gives no details), RainViewer (no longer has a nowcast).
- Cyprus DoM: `RADAR_Static.png`, `RADAR_PFO_MAX_Static.png`, `RADAR_LCA_MAX_Static.png` (dom.org.cy/RADAR_IMG) — at 13:26 UTC, Last-Modified was 13:20 UTC; the agromet page has a download list of raw ODIM HDF5 (`LONGRANGE_LCA_*.h5`, ~9 min interval). The WIS2 metadata `urn:wmo:md:cy-dom:weather.radar` says "Raw RADAR Data download in HDF5 [experimental]".
- Northern Cyprus Meteorology (kktcmeteor.org, HTTP only, IIS/ASP.NET): the "K.K.T.C. Radar ve Şimşek" ("Northern Cyprus Radar and Lightning") image `http://kktcmeteor.org/TahminDat/KKTCRADAR.jpg` (784×561, "MetcapPlus by Kemal DOKUYUCU", data from 13:06 UTC published at 13:14 UTC → ~8 min latency) + MGM Antalya PPI (`mgm.gov.tr/FTPDATA/uzal/radar/ant/antppi15.jpg`, 370 km range, 0.0° elevation; Cyprus at ~250–300 km), Hatay PPI and the MGM composite (`comp/compppi15.jpg`).

## What it means for cynowcast
- **The market gap is clear:** Apple has no next-hour here (see `apple-weather-next-hour.md`), RainViewer shut down its nowcast, Yr/Buienradar/DWD are out of region. We could be the only product that says "yağmur 12 dk sonra" ("rain in 12 min") for Girne (Kyrenia).
- The Northern Cyprus radar image (Cyprus area, colour-coded reflectivity + lightning) — its source is unknown, most likely a composite made from Cyprus DoM/MGM data; it can be used for a **cross-check** (visual comparison with our composite), it is not quantitative data.
- MGM Antalya PPI sees Cyprus at long range → a visual hint for **early detection** of systems coming from the north (over the Taurus mountains/the sea); but quantitative use is hard because of JPEG + long range + beam height.
- Local user trust: KitasWeather reviews complain that "pages often don't load" → **reliability/uptime** is a differentiator for us.

## Details
- Radar pages on the Northern Cyprus site: `kurumsal/Radarsimsek.aspx` (Northern Cyprus radar+lightning), `RadarDMI.aspx` (Antalya), `RadarDMI2.aspx` (Hatay), `RasarCMP.aspx` (combined). Times are UTC; local is stated as UTC+2.
- Northern Cyprus Girne station page (`tahminler/merkezler?m=GIRNE`): latest hourly conditions (weather text e.g. "ÇOK BULUTLU" ("mostly cloudy"), temperature, dew point, pressure, visibility, wind) + MGM WRF meteogram (`mgm.gov.tr/FTPDATA/sht/wrf/Girne.png`).
- KitasWeather (App Store id1486417863, developer Agathangelos Georgiou, v4.1): "weather forecasts, nowcasting and other information related with the weather in Cyprus"; according to Cyprus Mail the developer is a professional meteorologist with his own station network.
- Cyprus Weather Forecast (weather.cyi.ac.cy, Cyprus Institute + DoM, 2016): 5-day high-resolution model forecast, real-time monitoring at 13 locations, EN/GR/TR; no radar/nowcast (according to the launch article).
- A contract has been signed for a mobile warning system for Civil Defence in the Republic of Cyprus (search summary; not a radar product).

## Open questions
- The raw source of the "KKTC Radar ve Şimşek" image (which radar(s), which lightning network) and whether Northern Cyprus has its own weather radar — searches found no source saying a weather radar has been installed in Northern Cyprus.
- What KitasWeather's "nowcasting" feature is (the in-app screens should be examined; the App Store page gave 404 in WebFetch, the information comes from a search summary).
- Whether Cyprus DoM has an official mobile app has not been verified.
- Cyprus-specific radar apps on Google Play were not surveyed.
