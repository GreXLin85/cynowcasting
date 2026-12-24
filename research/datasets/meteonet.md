---
title: "MeteoNet – open reference weather dataset by Météo-France"
link: "https://github.com/meteofrance/meteonet"
year: 2020
kind: dataset
tags: [radar, rain-gauge, ground-stations, nwp, open-data, france, benchmark]
relevance: 2
status: skimmed
---

# MeteoNet

## TL;DR
- Open data prepared by Météo-France for ML: 2016–2018, the NW and SE quarters of France; radar + ground stations + AROME/ARPEGE NWP + satellite + land masks.
- Radar: 5 min, 0.01° (EPSG:4326) accumulated rainfall (1/100 mm) + reflectivity (dBZ) + quality code; stations are dense in the same area.
- Licence **Etalab Open Licence 2.0** (free including commercial use, attribution required). Also on Kaggle (katerpillar/meteonet).

## What it means for cynowcast
- One of the rare open sets with **radar + dense rain gauge** matching in a Mediterranean climate (SE region: Marseille/Nice, convective autumn rain — "épisodes cévenols"). The climate setting most similar to Cyprus.
- Use: test our point-based onset/duration verification code with radar-vs-gauge; practise calibrating the Z-R relation / bias correction logic against gauges.
- Size: monthly `.tar.gz` chunks; choosing a few months from the SE region only keeps us within 16 GB.

## Details
- Radar time step: "The time step between two radar scans is 5 min", 288 maps per day; coordinates in `radar_coords_ZONE.npz` (lats/lons).
- Old reflectivity product 2016-01-01→2018-10-30 (0–53 dBZ levels); new product 2018-02-01→2018-12-31 (0.1 dBZ, rain probability %, measurement height).
- Missing values: rainfall −1, quality 255, reflectivity 255 (old) / −200 (new).
- File structure: year/month `.tar.gz` → 10–11-day `.npz` chunks (`/data/NW/radar/rainfall/...`).
- Documentation: https://meteofrance.github.io/meteonet/ ; toolbox `meteonet_toolbox`.
- Citation: Larvor et al., "MeteoNet, an open reference weather dataset by METEO FRANCE", 2020.

## Open questions
- The main download server (meteonet.umr-cnrm.fr) did not respond on 2026-12-12; the Kaggle copy should be preferred – its availability is still to be checked.
- The ground station time step (known to be 6 min) was not confirmed from the documentation.
