---
title: "Errors inherent in the radar measurement of rainfall at attenuating wavelengths"
link: "https://doi.org/10.1175/1520-0469(1954)011<0058:EIITRM>2.0.CO;2"
year: 1954
kind: paper
tags: [attenuation, x-band, qpe, wradlib]
relevance: 2
status: skimmed
---

# Hitschfeld & Bordan 1954 — Gate-by-gate attenuation correction

## TL;DR
- J. Meteor. 11, 58–67. Errors in rain measurement at attenuating wavelengths (C/X); the classic formulation of gate-by-gate forward correction along the beam with a k–Z relation (k = a·Z^b).
- Forward correction is **unstable** with respect to calibration error and k–Z coefficient error: the error explodes as PIA grows → in practice an upper bound/constraint is needed.
- wradlib `atten.correct_attenuation_hb` implements this method.

## What it means for cynowcast
- With the X-band Cyprus radars, the area behind intense convective cells is strongly attenuated (the beam may pass through cells over the sea before reaching Girne (Kyrenia)). HB alone is risky; use either the constrained version (`kraemer-2008-attenuation.md`) or a PHIDP-based one (`testud-2000-zphi.md`, `diederich-2015-specific-attenuation.md`).
- Also, the Cyprus calibration offsets (~−19 dB reported) break HB directly: low measured Z → low PIA estimate.

## Details
- wradlib: `correct_attenuation_hb(gateset, *, coefficients=None, mode='except', thrs=59.0)`; default `coefficients = {a: 1.67e-4, b: 0.7, gate_length: 1.0 km}` (aimed at C-band). `mode`: `'zero'`, `'nan'`, `'except'` (`AttenuationOverflowError` when Z+PIA > `thrs`).
- wradlib `pia.md` notebook: example `coefficients=dict(a=8.0e-5, b=0.731, gate_length=1.0), mode="warn", thrs=59.0`; according to the notebook, Hitschfeld & Bordan **themselves rejected** this unconditional forward approach; small profile differences create instability.
- Harrison et al. 2000 variant: limit PIA so that it corrects rain intensity by at most a factor of 2 (≈4.8 dB for b=1.6): `pia.clip(max=4.8)` (`a=4.57e-5, b=0.731`).
- For Cyprus, remember to pass `gate_length=0.1` (100 m gates).

## Open questions
- k–Z coefficients (a, b) for X-band depend on DSD and temperature; which values fit Cyprus winter rain? (Literature values not verified.)
