---
title: "Northern Cyprus Meteorology Department (kktcmeteor.org) – Girne and Northern Cyprus station observations, daily rainfall totals"
link: "http://kktcmeteor.org/tahminler/merkezler?m=GIRNE"
year: 2026
kind: dataset
tags: [rain-gauge, ground-truth, kyrenia, kktc, synop, daily-rainfall, scraping]
relevance: 3
status: read
---

# Northern Cyprus Meteorology (Girne station)

## TL;DR
- **The only official source that measures in Girne (Kyrenia) itself.** The latest hourly conditions are published for the "Girne Deniz Meteoroloji İstasyonu" (Girne Marine Meteorology Station): weather text (e.g. "ÇOK BULUTLU" ("mostly cloudy"), "YAGIS KESILMIS" ("rain has stopped")), temperature, dew point, pressure, visibility, wind; UTC stamped, e.g. `12.12.2026 13:00`. There are also 06–06 UTC **daily rainfall totals** and a table of the last 7 days (e.g. 11→12.12.2026 Girne 1.2 mm, Nicosia (Lefkoşa) 1.3, Ercan 1.8).
- Access is only possible by **HTML scraping**: IIS/ASP.NET, HTTP only (443 did not connect), no API/CSV, and `.aspx` → 301 redirect to the URL without the extension. Licence: "© 2026, Tüm Hakları Saklıdır" ("All rights reserved").
- There is **no** rainfall at minute/10 min resolution. The same station (WMO **17510 Kyrenia**) is available as hourly SYNOP on OGIMET in machine-readable form (see `ogimet-synop.md`). That is a cleaner channel.

## What it means for cynowcast
- **(b) Girne ground truth:** the hourly weather text and the 17510 SYNOP `ww` code answer "is it raining now?" at hourly resolution. The daily total (06–06 UTC) can be used to check the 24-hour accumulation of our radar QPE at the Girne pixel.
- Not enough for minute-level onset verification. In the long run we will need to install our own cheap rain gauge in Girne (tipping bucket + ESP32, 1 min), or collect user feedback ("şu an yağıyor mu? evet/hayır" ("is it raining now? yes/no")). This could also be treated as a product feature.
- The other stations along the north coast (Alsancak, Lapta, Akdeniz, Esentepe, Çamlıbel, Boğaz, Alevkaya) are useful for sampling the orographic effect. They fill this gap because the DoM AWS network in the south (`cyprus-dom-aws.md`) is on the south side of the mountains.
- Collection strategy: run an hourly scrape (`kktc-geneltablo`) and a daily scrape (`toplam-yagislar`) and write to parquet. For robots/load, 1 request per hour is enough.

## Details
- **Pages (verified on 2026-12-12):**
  - `http://kktcmeteor.org/tahminler/merkezler?m=GIRNE`: Girne latest conditions (hourly) + 3-day forecast + MGM WRF meteogram (`https://www.mgm.gov.tr/FTPDATA/sht/wrf/Girne.png`). The list of centres includes Lefkoşa, Girne, Güzelyurt, Gazimağusa, Yenierenköy, İskele, Lapta, Akdeniz, Alevkaya, Beyarmudu, Boğaz, Çamlıbel, Ercan, Esentepe, Geçitkale, Lefke.
  - `http://kktcmeteor.org/sondurumlar/kktc-geneltablo`: all centres in one table (Date/Time UTC, Weather, Temperature, Humidity, Pressure, Visibility, Wind). This table has no rainfall amount, only the weather text.
  - `http://kktcmeteor.org/sondurumlar/toplam-yagislar`: "Son Ölçülen Toplam Yağışlar: 11.12.2026 06:00 – 12.12.2026 06:00 (UTC)" ("Latest measured total rainfall"), mm per station (Akdeniz 11.3, Girne 1.2, Lefkoşa 1.3, Ercan 1.8, Dipkarpaz 6.8 …) and a detailed 7-day table.
  - `http://kktcmeteor.org/verianaliz/Analyse-rain`: monthly areal rainfall analysis (e.g. October 2026 Northern Cyprus areal 59.8 mm; 1991–2020 normal 23.7 mm) + PDF `verianaliz/Analyzerain/AnalizYagis.pdf`. For climatology and context.
  - Radar pages (`kurumsal/Radarsimsek`, `RadarDMI`, `RadarDMI2`, `RasarCMP`): images, not numerical data (see `mgm-turkey-radar.md`, `projects/cyprus-kktc-radar-apps.md`).
- **Time:** the site uses UTC and says "local time UTC+2" (December 2026).
- **Constraints:** no HTTPS. Some pages use ASP.NET ViewState, but GET is enough for reading. If the table HTML changes the scraper breaks, so **OGIMET 17510** should be the primary source and the Northern Cyprus site the secondary one.

## Open questions
- Does the Girne station have an automatic rain gauge, and is 10 min/1 min data kept? It can be requested from the department (+90 392 227 17 30); according to the `kurumsal/ozel_hizmet_ucretleri` page, data requests may be charged.
- Is there official archive access to past hourly/daily Girne data (other than a paid request)?
- Are the empty cells in the daily totals (e.g. Yeşilırmak, İskele "Yok" ("none")) missing measurements or zero rainfall?
- A one-to-one mapping of the weather texts (e.g. "YAGIS KESILMIS") to SYNOP `ww` codes should be drawn up.
