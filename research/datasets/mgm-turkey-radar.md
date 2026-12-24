---
title: "Turkey MGM radar images (Antalya, Hatay, composite) – Cyprus coverage"
link: "https://www.mgm.gov.tr/FTPDATA/uzal/radar/ant/antppi15.jpg"
year: 2026
kind: dataset
tags: [radar, turkey, mgm, images, cross-check, upstream-detection]
relevance: 1
status: read
---

# MGM radar (Antalya/Hatay)

## TL;DR
- MGM lists 19 operational radars (mostly C-band, e.g. Antalya and Adana from the 2010–2012 generation, Karaman 2015). **There is no MGM weather radar in Northern Cyprus** (not on the MGM radar network page, and no source was found in searches).
- Radars that see Cyprus: **Antalya PPI** (`ant/antppi15.jpg`, 0.0° elevation, Max Range 370 km, 880×720 JPEG; the north coast of Cyprus is at ~250–300 km), **Hatay PPI** (`hty/htyppi15.jpg`, eastern Cyprus at ~250 km) and the **composite** (`comp/compppi15.jpg`). There are also `*max15.jpg` (MAX product) files. All can be fetched over HTTP with no key.
- Only colour-palette JPEGs. Raw data (HDF5/BUFR) is not free; it is sold through MGM's "MEVBİS" data sales system. Licence: "© 1998–2026 MGM. Her Hakkı Saklıdır." ("All rights reserved").

## What it means for cynowcast
- **No quantitative use:** JPEG, long range (beam height at 300 km is ~5 km+ even at 0° elevation), ~15 min+ latency. Should not be taken as QPE or model input.
- **Qualitative value:** seeing systems coming to Girne (Kyrenia) from the north, over the Anatolian coast and the sea, beyond the northern range limit of the DoM radars. It could give an "upstream" warning at a 60 min+ horizon for cells approaching Girne from the north/northwest. But for our 0–60 min target the DoM radars are very likely enough. Low priority.
- The composite/PPI can be used for a visual cross-check (sanity check) against our own composite.

## Update (measured 2026-12-12 19:35 UTC)
- **Latency is lower than thought:** `antppi15.jpg` image time 19:30:02Z, server Last-Modified 19:35:04 → **~5 min**. This is better than the 7–17 min latency of the DoM radars. Hatay and the composite also update in the same minute.
- **Geometry:** Antalya–Girne ~290 km. The 0° beam is at ~5 km+ above Girne (Earth curvature ~4.9 km + antenna height). So it does not see **low** rain in the shadow of the Beşparmak (Kyrenia) range better than LCA.
- **Value:** it shows cells approaching from the north/northwest over the sea between Cyprus and Anatolia, earlier than the DoM radars and without the mountain obstacle. There were distinct cells in this area at the time of the test.
- **How to use it:** palette decoding (16 colours in the legend → dBZ) and polar → UTM geographic mapping (range rings 100 km; centre = Antalya radar). Licence "Her hakkı saklıdır" ("all rights reserved"): personal/experimental use only.

## Details
- Verified URLs (Last-Modified 2026-12-12 13:29 UTC):
  - Antalya: `https://www.mgm.gov.tr/FTPDATA/uzal/radar/ant/antppi15.jpg`, `.../ant/antmax15.jpg`
  - Hatay: `.../hty/htyppi15.jpg`, `.../hty/htymax15.jpg`
  - Composite: `.../comp/compppi15.jpg`, `.../comp/compmax15.jpg`
  - The `ada/` (Adana) and `kar/` (Karaman) paths returned 302, so they are not published under these names.
- Image label (Antalya): "PPI Z_000_370, Task: SURVEILLANC, PRF: 400Hz, Elevation: 0.0, Max Range: 370 km", dBZ scale 2–72. In Antalya, data from 13:06:02Z was published at 13:11 UTC (~5 min latency). Successive updates were seen between 13:11 and 13:29, so publication seems to come at ~15–20 min intervals.
- **Caution:** the Hatay PPI file had a Last-Modified of 13:29 UTC, but the timestamp inside the image was **09:18Z**. Even if the file is refreshed, the content can be stale. Do not trust it without reading the time inside the image.
- The Northern Cyprus Meteorology site embeds these images directly (`kurumsal/RadarDMI` = Antalya, `RadarDMI2` = Hatay, `RasarCMP` = composite).
- MGM radar network list: https://www.mgm.gov.tr/Genel/meteorolojiradarlari.aspx?s=radaragi

## Open questions
- Animation frames 1–14 (`antppi1.jpg` …) showed the same Last-Modified. Are they really different times, or written all at once? The animation frame interval is unclear.
- Access conditions (academic/free) and price of MGM raw radar data (MEVBİS).
- Why the Hatay radar appears separately in MGM's list of 19 (a new installation?) and how often the stale image problem occurs.
