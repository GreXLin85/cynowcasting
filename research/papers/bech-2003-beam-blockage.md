---
title: "The Sensitivity of Single Polarization Weather Radar Beam Blockage Correction to Variability in the Vertical Refractivity Gradient"
link: "https://doi.org/10.1175/1520-0426(2003)020<0845:TSOSPW>2.0.CO;2"
year: 2003
kind: paper
tags: [beam-blockage, dem, refractivity, qc, wradlib]
relevance: 3
status: skimmed
---

# Bech et al. 2003 — Beam blockage and refractivity sensitivity

## TL;DR
- Bech, Codina, Lorente, Bebbington; J. Atmos. Oceanic Technol. 20, 845–855. The Vallirana radar near Barcelona (650 m ASL, complex orography), with 3 years of Barcelona radiosonde data.
- Proposes a simple **interception function** between the radar beam and the topography (wradlib `qual.beam_block_frac` = Eq. 2 + Appendix); tested under different propagation conditions.
- The correction is quite robust: **deviations of 1 dB** from the correction under standard propagation occur **less than 10% of the time**.

## What it means for cynowcast
- PBB/CBB maps serve (a) elevation selection / "lowest usable beam", (b) the composite QI, and (c) Z correction under partial blockage. In this work we made a preliminary calculation for the Girne (Kyrenia) direction with GLO-90 (see `cyprus-dom-radars.md`): **LCA 1.36 deg CBB≈0.03, LCA 0.5 deg ≈0.96; PFO 0.5 deg =1.0, 1.36 deg ≈0.51, 2.22 deg =0.0.**
- Barcelona is a coastal Mediterranean site, similar to our coastal radars; but winter ducting/anaprop over the sea must be checked separately for Cyprus.

## Details
- PBB formula (wradlib code): `y = th − bh`, `ya = y/a`;
  `PBB = (ya·sqrt(a² − y²) + a·arcsin(ya) + π·a/2) / (π·a)`; `ya < −1 → 0`, `ya > 1 → 1`. `a` = half-power beam radius (`wrl.util.half_power_radius(r, bw)`), `bh` = `wrl.georef.bin_altitude(r, el, sitealt, ke=4/3)`. The refractivity gradient is ignored (correct in most cases, except super-refraction).
- CBB = cumulative maximum of PBB along the beam (`wrl.qual.cum_beam_block_frac`).
- Rule of thumb (common in the literature, e.g. Loulli 2025 for PFO): exclude gates with CBB > 0.5; for CBB ≤ 0.5 correct with `Z_corr = Z − 10·log10(1 − CBB)`.
- Code (Girne profile calculation, used in this work):
  ```python
  bh = wrl.georef.bin_altitude(r, el, site_alt, re=6371000, ke=4/3)
  a  = wrl.util.half_power_radius(r, 1.0)
  pbb = np.nan_to_num(wrl.qual.beam_block_frac(terrain, bh, a)); cbb = np.maximum.accumulate(pbb)
  ```

## Open questions
- Refractivity gradient statistics for Cyprus (Nicosia (Lefkoşa)/Larnaca radiosonde?) — winter vs summer difference in anaprop frequency.
- Within the azimuthal beam width (1 deg), average at least 3 sub-rays instead of a single-ray profile (valley/peak transitions in the Girne direction).
