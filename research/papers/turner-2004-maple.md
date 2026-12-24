---
title: "Predictability of Precipitation from Continental Radar Images. Part III: Operational Nowcasting Implementation (MAPLE)"
link: "https://doi.org/10.1175/1520-0450(2004)043<0231:POPFCR>2.0.CO;2"
year: 2004
kind: paper
tags: [maple, vet, semi-lagrangian, scale-filtering, wavelet, operational]
relevance: 2
status: skimmed
---

# Turner, Zawadzki & Germann 2004 — MAPLE

## TL;DR
- Filtering out unpredictable scales lowers the RMS error; predictability is measured for each scale with a wavelet transform, and optimal forecast filters are designed.
- Over 4 events, the mean correlation at 4 h lead time goes **0.50 → 0.62** (with filtering).
- MAPLE = VET + semi-Lagrangian advection + scale-based filtering + rescaling of the filtered field.

## What it means for cynowcast
- The logic is in the same family as S-PROG in pysteps: removing small scales over time in a deterministic forecast improves MAE/RMSE but suppresses intense cores (heavy rain). It suits the "will rain start?" (low threshold) question for Girne (Kyrenia); it does not suit a "heavy shower" warning.
- The rescaling step = the counterpart of probability matching in pysteps (`probmatching_method`); it should be kept on.

## Details
- Data: US continental radar composites, 4 rain events; wavelet-based scale decomposition (pysteps uses an FFT/Gaussian bandpass).
- MAPLE was later tested in the Swiss Alps (see mandapaka-2012-alpine-orography).

## Open questions
- The full text was not read; there are no filter coefficients or numbers for 30/60 min. Our relevant horizon is ≤60 min — the 4 h result only gives a direction.
