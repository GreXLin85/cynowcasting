---
title: "Verification of Nowcasts from the WWRP Sydney 2000 Forecast Demonstration Project"
link: "https://doi.org/10.1175/1520-0434(2004)019<0073:VONFTW>2.0.CO;2"
year: 2004
kind: paper
tags: [verification, point-verification, rain-gauge, s-prog, cell-tracking, timing]
relevance: 3
status: read
---

# Ebert et al. 2004 — Sydney 2000 FDP nowcast verification

## TL;DR
- Verification of 9 nowcast systems (S-PROG, TITAN, Gandolf, Auto-Nowcaster, CARDS, Nimrod, etc.) in an operational setting against radar analyses, 90 rain gauges and observers.
- Cell tracking algorithms forecast the location of the strongest cells at 1 h with a mean error of **15–30 km**; area tracking schemes ~20 km. **The exact location of heavy rain cannot be forecast beyond the first 10–20 min.**
- **Against radar analysis**, the algorithms always beat persistence; **against point rain gauges they struggle to beat persistence** (difference in space/time resolution).

## What it means for cynowcast
- The most direct warning for the point product (Girne (Kyrenia)): verified against gauges, skill will look much lower than in radar-grid verification. Verify on two levels: (a) against the radar grid, (b) against the station(s) near Girne; and answer for the point with a neighbourhood/probability.
- S-PROG finding: clearly better than EXTRAP and PERSIS in MAE and spatial correlation, light-rain CSI **~0.25** at 60 min; but after 10 min almost nothing >20 mm/h remains, and at 60 min >5 mm/h is badly underforecast → S-PROG alone is not enough for intensity.
- Onset/cessation: in hail forecasting, two algorithms caught start/end within **30 min** of observations — a historical reference for "onset" verification.

## Details
- S-PROG at 1 km, 10 min steps, 1 h horizon; ~10 km location error at ~30 min (slightly more than EXTRAP, due to smoothing).
- Bellon & Austin (1978) reference: CSI 0.33 (>1 mm/h) and 0.12 (>5 mm/h) for Montreal summer storms (≈6 km). Gandolf in the UK: CSI 0.47 at 30 min for 15 min accumulation over a 2.5 km² catchment.
- Verification methods: CRA (Ebert & McBride) decomposition into location/volume/pattern error, CSI, HK score, MAE.
- Text: https://www.nssl.noaa.gov/users/brooks/public_html/papers/ebertetalS2K.pdf

## Open questions
- 10 min gauge accumulations vs our claim of 1 min resolution: can a 1 min point forecast be verified? We will probably need to verify in 5–10 min windows.
