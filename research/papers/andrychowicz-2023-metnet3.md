---
title: "Deep Learning for Day Forecasts from Sparse Observations (MetNet-3)"
link: "https://arxiv.org/abs/2306.06079"
year: 2023
kind: paper
tags: [deep-learning, metnet, google, operational, station-data]
relevance: 1
status: skimmed
---

# MetNet-3 (Andrychowicz et al. 2023)

## TL;DR
- Radar (MRMS, last 90 min), stations (last 6 hours), GOES and the HRRR analysis state → forecasts up to 24 hours; precipitation at 1 km / 2 min, surface variables at 4 km / 5 min.
- 227M parameters, 512 TPUv3 cores × 7 days. Operational in Google Search. Case-study CSI (ENS vs MetNet-3): 1 h 0.45 vs 0.59, 6 h 0.33 vs 0.41, 24 h 0.18 vs 0.17.
- Weights not released.

## What it means for cynowcast
- We can't use it (no weights, needs TPUs). The idea: use **sparse station observations** (later, an ESP32 rain sensor) together with the dense radar input; in point calibration (EXP-ML3), local sensor data could serve as a target or feature.

## Details
- A full CONUS forecast takes ~10 min; ~1 s per lead time.

## Open questions
- None.
