---
title: "Nowcasting of Convective Rainfall Using Volumetric Radar Observations (ANVIL)"
link: "https://doi.org/10.1109/TGRS.2020.2984594"
year: 2020
kind: paper
tags: [anvil, vil, growth-decay, ari-model, cascade, convective]
relevance: 2
status: skimmed
---

# Pulkkinen, Chandrasekar, von Lerber & Harri 2020 — ANVIL

## TL;DR
- ANVIL (Autoregressive Nowcasting using VIL): uses **VIL**, derived from volumetric radar, as a proxy instead of surface rain. It splits VIL into scales and applies a separate ARI (autoregressive integrated) model to each scale → it tries to capture growth/decay. A combination of S-PROG and RadVil.
- Dallas–Fort Worth NEXRAD, 2018–2019, 10 convective events: **up to 25%** better skill in the first hour than RadVil, S-PROG and LP-R.
- According to the authors, its applicability to other rain types is limited.

## What it means for cynowcast
- We have raw ODIM volumes (8 PPIs, 0.5°–30°) → VIL can be computed; pysteps has `nowcasts.anvil`. It should be tested as an alternative to S-PROG for convective events (EXP-TBD: anvil vs sprog).
- Advantage: even if Girne (Kyrenia) is blocked by the mountain at low elevations, VIL is a vertical column integral, so it may be less sensitive to blockage (hypothesis).
- Disadvantage: X-band attenuation and the ~-15 dB calibration offset directly corrupt VIL (VIL ∝ Z^(4/7)); calibration/attenuation correction is required first.

## Details
- IEEE TGRS 58(11):7845–7859. Follow-up: SLANVIL (ANVIL + localized S-PROG).

## Open questions
- ANVIL's behaviour in the mixed stratiform/convective rain of winter Cyprus lows is unknown; a 9.3 min volume interval may be coarse for the ARI(1) difference.
