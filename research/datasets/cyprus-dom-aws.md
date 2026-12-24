---
title: "Cyprus Department of Meteorology – Automatic Weather Station (AWS) network, real-time 10-min data (CyDoM.xml + agromet JSON)"
link: "https://www.dom.org.cy/AWS/OpenData/CyDoM.xml"
year: 2026
kind: dataset
tags: [rain-gauge, aws, ground-truth, cyprus, real-time, 10-min, validation]
relevance: 3
status: read
---

# Cyprus DoM AWS (10 min real time)

## TL;DR
- Cyprus DoM publishes the latest 10 min measurements of **53 AWS** in an open XML with no key: `https://www.dom.org.cy/AWS/OpenData/CyDoM.xml` (~100 KB; at 2026-12-12 13:18 UTC it was stamped `2026-12-12 15:10 (Local Time)` → latency ≲10 min). Fields include `Accumulated Rainfall (10 min.)`, and at some stations `Rain Intensity (10 min.)` and `Accumulated Rainfall (24 hours)`.
- The same data is also on the agromet site's JSON endpoints: `GET https://agromet.dom.org.cy/stations_data/get_stations` (53 stations, lat/lon/altitude/code) and `GET .../stations_data/get_stations_data` (10 min rain/temperature/humidity/wind for all stations, `date_time: "15:00 - 15:10, 12/12/2026"`).
- **Limitation:** all stations are south of the Green Line. Closest to Girne (Kyrenia): Λευκωσία/LEFKOSIA (35.164 N, 33.356 E, 159 m) ~20 km, Μάμμαρι/MAMMARI ~21 km, ATHALASSA ~23 km, VISITOR ~23 km. All are on the south (Mesaoria) side of the Beşparmak (Kyrenia) range (Pentadaktylos). **There is no archive endpoint**, only the "latest state"; we must collect the history ourselves.

## What it means for cynowcast
- **The best machine-readable ground measurement for radar→rain calibration and live verification.** The 10 min totals are used to compare our radar QPE (Z–R or DoM's R product) point by point at 53 sites in southern Cyprus: bias, multiplicative mean-field bias correction, POD/FAR (rain yes/no) and so on.
- **Not direct ground truth for Girne.** The nearest stations are ~20 km away and on the other side of the mountains; orographic rain on the north coast is different. For Girne's own point, use `ogimet-synop.md` (17510 Kyrenia, hourly) and `kktc-meteor.md` (daily total).
- Immediate task (**EXP: gauge-logger**): fetch CyDoM.xml with cron **every 10 min** and write it to parquet. About 53 × 52 560 rows per year, a few MB. This builds a gauge archive that matches the radar files. There is no radar archive either (see `cyprus-dom-radars.md`, `wis2-global-cache.md`), so we need to start collecting both together.
- Not enough for onset verification (minute resolution); the best resolution is 10 min. We can check a "rain starts in 12 min" forecast within a ±10 min window.

## Details
- **XML structure:** `<meteorology><copyright/><stations><station><station_code/><station_latitude/><station_longitude/></station>…</stations><observations><station_code/><date_time>YYYY-MM-DD HH:MM (Local Time)</date_time><observation><observation_name/><observation_value/><observation_unit/></observation>…</observations>×53</meteorology>`.
- `observation_name` values seen (2026-12-12): `Accumulated Rainfall (10 min.)`, `Accumulated Rainfall (24 hours)`, `Rain Intensity (10 min.)`, `Air Temperature (1.2m)`, `Air Temperature (5cm)`, `Relative Humidity (1.2m)`, `Wind Speed (10m)` [Knots], `Wind Speed (2m)` [m/s], `Wind Direction (10m)`, `Atmospheric Pressure (Station Level|Mean Sea Level|QNH)`, `Global Radiation`, `Direct Solar Radiation`, `Snow Depth`, airport runway winds. Not every station has every field: LEFKOSIA has only 10 min and 24 hour rainfall, no pressure.
- **Time:** it says "Local Time". The Republic of Cyprus is EET (UTC+2) in winter and EEST (UTC+3) in summer. Take care with DST when converting to UTC (`zoneinfo("Asia/Nicosia")`).
- **Licence:** the XML says "Weather Data Copyright The Cyprus Department of Meteorology… intended as a guide only"; there is no explicit CC licence. DoM's surface observation metadata in WIS2 is under the "core" data policy (see `wis2-global-cache.md`). Using it with attribution seems reasonable; for commercial use we need to ask DoM (metservice@dom.moa.gov.cy).
- **Other:** a 24-hour meteogram PNG per station: `https://dom.org.cy/AWS/PNG/<CODE>.png` (e.g. LEFKOSIA.png, ~80 KB). Agromet also has `POST /weather/get_aws_data` (needs a csrf token), which returns station details, but it is unnecessary because the XML gives the same data without a token.
- **History (daily):** the agromet pages `climate/daily_temp_rain` and `climate/precipitation` give links to monthly **PDFs** (e.g. `Daily Precipitation Data for 04_2026_GR.pdf`, `Tmax_Tmin_Precipitation_11_2026.pdf`). These are daily totals and only for the southern stations. They can be used for an event catalogue, but the PDFs need parsing.
- Example read:
  ```python
  import requests, defusedxml.ElementTree as ET  # external XML: defusedxml instead of stdlib
  r = ET.fromstring(requests.get("https://www.dom.org.cy/AWS/OpenData/CyDoM.xml", timeout=20).content)
  for o in r.findall("observations"):
      obs = {x.findtext("observation_name"): x.findtext("observation_value") for x in o.findall("observation")}
      print(o.findtext("station_code"), o.findtext("date_time"), obs.get("Accumulated Rainfall (10 min.)"))
  ```

## Open questions
- Rain gauge type and resolution (tipping bucket 0.1 mm or 0.2 mm?). Values come as `0.0` and `0.00`; the number of decimals varies by station.
- Is the end of the 10 min window the time in the stamp? The "15:00 - 15:10" in the JSON suggests the stamp is the end; this needs to be confirmed.
- When the XML updates and how often it drops out. Run the logger for a few days and count the missing slots.
- Can DoM AWS data be obtained via WIS2/BUFR (cy-dom surface-based-observations) at higher resolution or for past dates?
- Should mountain stations (Troodos 1730 m etc.) be handled separately in calibration because of radar beam blockage?
