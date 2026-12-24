---
title: "Large-Sample Evaluation of Radar Rainfall Nowcasting for Flood Early Warning"
link: "https://doi.org/10.1029/2021WR031591"
year: 2022
kind: paper
tags: [verification, threshold-exceedance, lead-time, false-alarm, consistency, pysteps]
relevance: 2
status: skimmed
---

# Imhoff et al. 2022 — Large-sample evaluation of nowcasts for early warning

## TL;DR
- 659 events, 12 Dutch catchments; RM-S, RM-DR, PS-D, PS-P (20 members) + EP and "zero precipitation" (ZP) benchmarks; a 12 h runoff forecast from every 5 min nowcast.
- Threshold exceedance is forecast this much earlier than ZP on average: **EP 223, RM-S 196, RM-DR 213, PS-D 119, PS-P 143 min** — but EP "buys" this with a high FAR and inconsistent forecasts; PS-D/PS-P have the lowest FAR and **inconsistency index** values.
- Error grows with rain intensity and spatial variability; the forecast rain volume is a critical factor.

## What it means for cynowcast
- A verification design lesson for "onset"-type products: report not only "how early it warned" but also **FAR and consistency between successive forecasts** (flip-flop). In Girne (Kyrenia), a message like "yağmur 23 dk sonra başlayacak" ("rain will start in 23 min") that jumps around every 9 min destroys user trust.
- EXP-TBD (onset verification): the trio of lead time gain + FAR + inconsistency index.

## Details
- Literature summary in the introduction: the maximum skilful lead time is <30 min for convective storms, ~2 h for large-scale/persistent events, and at most ~6 h for continental-scale stratiform rain.
- Berenguer et al. (2005) and Heuvelink et al. (2020): 10–170 min anticipation gain in runoff forecasting with nowcasts.

## Open questions
- Take the exact definition of the inconsistency index from the paper and adapt it to our point-onset product.
