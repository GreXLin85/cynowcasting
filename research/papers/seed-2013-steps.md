---
title: "Formulation and evaluation of a scale decomposition-based stochastic precipitation nowcast scheme"
link: "https://doi.org/10.1002/wrcr.20536"
year: 2013
kind: paper
tags: [steps, ensemble, radar-error, spread-skill, cascade]
relevance: 3
status: skimmed
---

# Seed, Pierce & Norman 2013 — revised formulation of STEPS

## TL;DR
- The Bowler et al. (2006) formulation is revised for performance on large domains, **inclusion of radar observation errors**, and blending of multi-source forecasts; problem areas and their solutions are discussed.
- UK routine verification: STEPS blends the nowcast with high-resolution NWP in near-optimal proportions.
- **Ensemble spread is a good indicator of the error of the control (unperturbed) member.**

## What it means for cynowcast
- The spread–skill relation is very valuable for the product: we can show the ensemble spread at the Girne (Kyrenia) point to the user as a "confidence" indicator (e.g. "start time ±X min").
- Radar error model: Cyprus X-band data has large calibration offsets and attenuation (see the loulli-2024/2025 cards) → input uncertainty should be added to the ensemble, or at least acknowledged.
- `noise_method='nonparametric'` in pysteps cites this paper (Imhoff 2020 PS-P configuration).

## Details
- Water Resources Research 49:6624–6641. Open-access PDF: https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/wrcr.20536 (according to OpenAlex).

## Open questions
- The default parameters in the full text (cascade levels, AR order, noise settings) were not read; extract them from the PDF if needed.
