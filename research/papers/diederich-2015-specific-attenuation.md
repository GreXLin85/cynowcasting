---
title: "Use of Specific Attenuation for Rainfall Measurement at X-Band Radar Wavelengths (Part I: calibration & PBB; Part II: rainfall vs gauges)"
link: "https://doi.org/10.1175/JHM-D-14-0066.1"
year: 2015
kind: paper
tags: [x-band, specific-attenuation, r-a, calibration, beam-blockage, dual-pol]
relevance: 3
status: skimmed
---

# Diederich et al. 2015 — R(A) at X-band

## TL;DR
- Diederich, Ryzhkov, Simmer, Zhang; J. Hydrometeor. 16, 487–502 (Part I) and 503–516 (Part II, https://doi.org/10.1175/JHM-D-14-0067.1). Two overlapping twin polarimetric X-band radars in Germany, summers 2011–13 (wradlib's BoXPol sample data, from the same group, is in GAMIC format). Uses the R(A) method of Ryzhkov et al. 2014 (JTECH 31:599–619, https://doi.org/10.1175/JTECH-D-13-00038.1).
- Part I: **Z(A)** is computed from R(A) relations and compared with the measured Z to estimate the **calibration offset and PBB**; results agree with ZH–ZDR–KDP self-consistency and DEM-based PBB; the effect of A's temperature dependence is small; a reliable bias needs an average over several events.
- Part II: **R(A), supplemented by R(Z) in segments with low total ΔΦDP**, gives the best correlation and the lowest bias/RMSE against hourly/daily gauges; R(KDP) comes next (replaced by R(Z) for R<8 mm/h). R(KDP) is more sensitive to clutter contamination.

## What it means for cynowcast
- The Cyprus radars are in the same class (X-band dual-pol): **R(A) is immune to calibration error (and partial blockage)** → given Loulli 2025's finding of a ~−19 dB offset, it is the strongest alternative to Z-based QPE.
- Also, the Part I method = a **self-calibration** tool for us: from the Z(A) − Z_measured difference we can estimate the current offset and the LCA 0.5 deg PBB from the data.

## Details
- Py-ART table (citing Diederich 2015, 10 °C): X-band **R = 45.5·A^0.83** (A in dB/km), C-band 250·A^0.91.
- Chain: process PHIDP → ΔΦDP → A(r) with ZPHI (`wrl.atten.specific_attenuation_zphi(..., alpha≈0.28 X-band)`) → R(A); if ΔΦDP is small, R(Z).
- The wradlib ZPHI notebook uses BoXPol GAMIC data → the closest example to our data structure.

## Open questions
- Is ΔΦDP precision with 8-bit PHIDP enough for R(A)? (BoXPol PHIDP is probably 16-bit.)
- alpha (A/KDP) and R(A) coefficients in Mediterranean winter rain; R(A) is invalid for beams above the melting layer (PFO over Girne (Kyrenia)).
