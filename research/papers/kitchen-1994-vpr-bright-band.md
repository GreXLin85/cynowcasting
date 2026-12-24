---
title: "Real-time correction of weather radar data for the effects of bright band, range and orographic growth in widespread precipitation"
link: "https://doi.org/10.1002/qj.49712051906"
year: 1994
kind: paper
tags: [vpr, bright-band, melting-layer, orographic, qpe]
relevance: 2
status: skimmed
---

# Kitchen, Brown & Davies 1994 — Parametric VPR correction

## TL;DR
- QJRMS 120, 1231–1254 (UK Met Office). A physical scheme that corrects for **bright band, range and low-level orographic growth** to estimate surface rain.
- An idealised **VPR shape** from a high-resolution RHI climatology; at each pixel, the heights of the profile's turning points (freezing level, etc.) are diagnosed from meteorological data (NWP); the profile is **weighted by the beam power profile** and surface rain is found by iterative solution.
- For frontal rain in southern England, the RMS error of instantaneous rain at 5 km pixels **fell by more than half** compared with a fixed range correction.

## What it means for cynowcast
- In Cyprus winter the freezing level is low: for Girne (Kyrenia), Open-Meteo historical-forecast (2023-12…2026-02, DJF) gives **freezing level p10/p50/p90 = 1490 / 2180 / 2560 m in rainy hours (≥0.5 mm/h)** (n=311 hours; all DJF hours 1530 / 2450 / 3340 m). The bright band is ~a few hundred m below the freezing level.
  - LCA 1.36 deg is at 1.0–1.9 km over Girne → risk of **bright band contamination** (overestimation) in cold events.
  - PFO 2.22 deg is at ~3.7–5.4 km over Girne → **snow/ice zone** (underestimation + overshooting).
- Simple VPR: beam-weighted correction with the NWP freezing level + an idealised profile (BB peak +X dB, −Y dB/km above it); add beam top − freezing level difference to the QI.

## Details
- wradlib has no ready-made VPR correction function; `qual.get_bb_ratio(...)` (position of a bin relative to the bright band) and `vpr.CAPPI/PseudoCAPPI` exist. We must write the implementation ourselves.
- Freezing level data: `https://historical-forecast-api.open-meteo.com/v1/forecast?latitude=35.335&longitude=33.319&hourly=freezing_level_height,precipitation` (this variable came back empty in the ERA5 archive API).

## Open questions
- Measuring Cyprus winter BB height/thickness: Loulli 2025 used GPM melting layer information; in our data we could try bright band detection with ZDR/Z via QVP (quasi-vertical profile) from the 9.6/18 deg sweeps (hard without RHOHV).
- Which model the Open-Meteo freezing level comes from (best-match) — cross-check with ERA5 or radiosonde.
