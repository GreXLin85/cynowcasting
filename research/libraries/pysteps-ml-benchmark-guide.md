---
title: "Benchmarking machine learning models with pysteps (pysteps user guide)"
link: "https://pysteps.readthedocs.io/en/stable/user_guide/machine_learning_pysteps.html"
year: 2026   # date the document was accessed (the page is continuously updated)
kind: library
tags: [pysteps, verification, benchmark, ml, guidelines]
relevance: 3
status: read
---

# pysteps ML benchmark guide

## TL;DR
- Don't compare blurry (error-minimizing) ML nowcasts directly with variance-preserving extrapolation using MSE: "different variance" → the ML model gets an unfair advantage.
- As the deterministic baseline, use not a single extrapolation but **the mean of a large enough ensemble** (STEPS/LINDA) or SPROG/ANVIL; use NMSE or scale-decomposed (Fourier/wavelet) scores.
- Quantile ML methods only give a **point** exceedance probability; spatial probability/hydrology needs a full ensemble.

## What it means for cynowcast
- Our product is a **point** (Girne (Kyrenia)) → quantile/probability ML (LightGBM, EXP-ML3) is exactly the area this guide calls "suitable"; no spatial ensemble needed.
- EXP-ML1/2 evaluation protocol: DGMR ensemble ↔ STEPS ensemble (CRPS, reliability, rank histogram); RainNet ↔ STEPS ensemble mean / SPROG (MAE, CSI, FSS). Mixed types will not be compared.

## Details
- Four types: variance-preserving deterministic, error-minimizing deterministic, quantile-based probabilistic, ensemble-based probabilistic.

## Open questions
- None.
