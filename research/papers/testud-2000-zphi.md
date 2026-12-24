---
title: "The Rain Profiling Algorithm Applied to Polarimetric Weather Radar (ZPHI)"
link: "https://doi.org/10.1175/1520-0426(2000)017<0332:TRPAAT>2.0.CO;2"
year: 2000
kind: paper
tags: [attenuation, zphi, phidp, x-band, dual-pol, wradlib]
relevance: 3
status: skimmed
---

# Testud et al. 2000 — ZPHI

## TL;DR
- Testud, Le Bouar, Obligis, Ali-Mehenni; J. Atmos. Oceanic Technol. 17(3), 332–356. Brings the TRMM rain-profiling idea to ground radar: the whole profile along the beam is solved **nonlocally** from the Z profile; the external constraint for stability = total **ΔΦDP** (H–V differential phase).
- The normalized intercept N0* is assumed constant along the beam (estimated by the algorithm); it includes a correction scheme for the backscatter phase (δ) that corrupts ΦDP at X/C-band.
- According to the abstract, the algorithm breaks down when the relative error in ΔΦDP **approaches ~58%**. Darwin C-band validation (Le Bouar et al. 2001, JTECH 18:1819–1837) shows "remarkable agreement" with gauges.

## What it means for cynowcast
- First choice for attenuation correction on the X-band Cyprus radars (PHIDP is available). wradlib: `atten.specific_attenuation_zphi(phidp, dbz, alpha, b, rng=2000.0)` → A_H; then `PIA = 2·∫A dr` and/or R(A) (see `diederich-2015-specific-attenuation.md`).
- **Risk:** Cyprus PHIDP is UV8 (±180 deg, 254 levels → ~1.4 deg quantization) and there is no RHOHV (hard to remove non-meteorological echo) → ΔΦDP is noisy, and ZPHI is meaningless at small ΔΦDP (light rain). Threshold: if ΔΦDP < ~2–3 deg, use Z-only correction or no correction.

## Details
- wradlib notebook (`docs/notebooks/attenuation/zphi.md`, BoXPol X-band, GAMIC file): `mask = RHOHV > 0.9`, `ah = wrl.atten.specific_attenuation_zphi(phidp, dbz, alpha=0.28, b=0.78, rng=2000.)`, `kdp_ah = ah / alpha`, `phical = kdp_ah.wrl.dp.phidp_from_kdp()`. References: Testud 2000, Ryzhkov 2014, Diederich 2015.
- Preprocessing: PHIDP unfolding/smoothing + KDP with `wrl.dp.phidp_kdp_vulpiani(phidp, dr=0.1, ndespeckle=5, winlen=7, niter=2)` (dr in km).
- Py-ART alternative: `pyart.correct.calculate_attenuation_zphi`.

## Open questions
- What mask to use without RHOHV? Candidate: SNRh threshold + `wrl.dp.texture(PHIDP)` threshold + Gabella map.
- System PHIDP offset (`phidp_offset=0` in the file) — should be estimated per radar with `wrl.dp.system_phidp_*`.
