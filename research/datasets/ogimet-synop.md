---
title: "OGIMET SYNOP/METAR archive – Cyprus stations incl. 17510 Kyrenia (Girne)"
link: "https://www.ogimet.com/cgi-bin/gsynres?lang=en&state=Cypr&osum=no"
year: 2026
kind: dataset
tags: [synop, metar, ground-truth, kyrenia, present-weather, history, cyprus]
relevance: 3
status: read
---

# OGIMET SYNOP (Cyprus)

## TL;DR
- OGIMET archives SYNOP/METAR reports from GTS/WIS2; **66 stations** are listed for Cyprus: DoM AWS in the south (WIGOS `0-196-0-01xxx`), 17600 Paphos, 17601 Akrotiri, 17607 Athalassa, 17609 Larnaca; in the north **17510 Kyrenia (35°19'48"N 33°23'24"E, 7 m)**, 17515 Lefkoşa, 17530 Geçitkale, 17505 Akdeniz, 17535 İskele, 17547 Dipkarpaz, 17550 Yenierenköy, 17500 Morphou etc.
- **17510 Kyrenia gives hourly SYNOP** (2026-12 example): `7wwW1W2` present weather (e.g. `78022` = ww 80 shower, `72522` = ww 25 shower in the last hour) + 6-hour `6RRRt` rainfall. Records go back to 2010 but with gaps (2018-01 empty, 2023-01 NIL).
- Access: simple HTTP CSV (`getsynop`, `getmetar`), free; for METAR, LCEN (Ercan) every 30 min.

## What it means for cynowcast
- **The only machine-readable source found (apart from the Northern Cyprus site) for point ground truth in Girne (Kyrenia)**: hourly "rain yes/no" (ww 50–99 and last-hour codes 20–29) → we can verify our onset forecasts with POD/FAR **at hourly resolution**. Not enough for minute-resolution onset (rain amount is per 6 h).
- Past SYNOPs (2010→, with gaps) + IMERG can give an **event catalogue** for Girne (on which day/hour it rained) → event selection later as the radar archive grows.
- Ercan METAR (LCEN, 30 min, `RA`, `SHRA`, `TS`) is a second check point (~20 km SE).

## Details
- Raw SYNOP: `https://www.ogimet.com/cgi-bin/getsynop?block=17510&begin=YYYYMMDDHHmm&end=YYYYMMDDHHmm` → one `17510,YYYY,MM,DD,HH,mm,AAXX ...==` per line.
- METAR: `https://www.ogimet.com/cgi-bin/getmetar?icao=LCEN&begin=...&end=...`.
- Daily summary table (66 stations): `gsynres?lang=en&state=Cypr&osum=no` (Prec. mm column).
- Decode: `pymetdecoder` (SYNOP) / `metar` packages; ww codes WMO 4677.
- Example (2026-12-11 07:00 UTC): `17510 41559 70000 ... 78022` → ww=80 (slight rain shower).
- Note: Northern Cyprus stations may enter the GTS via Turkey (MGM), not WIS2 `cy-dom`; the WIGOS ID for 17510 is not in the list.

## Open questions
- OGIMET terms of use/rate limit (heavy scraping is not welcome) – space out requests; if needed, check alternative archives such as NOAA ISD / Meteostat.
- Work out how reliable the 6RRR rainfall group of 17510 is, and statistics on night/day report continuity.
- It is unclear whether the DoM AWS (0-196-0-01xxx) are archived on OGIMET at 10 min or hourly.
