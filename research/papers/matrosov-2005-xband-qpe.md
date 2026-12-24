---
title: "The Utility of X-Band Polarimetric Radar for Quantitative Estimates of Rainfall Parameters"
link: "https://doi.org/10.1175/JHM424.1"
year: 2005
kind: paper
tags: [x-band, dual-pol, kdp, attenuation, qpe, coastal]
relevance: 2
status: skimmed
---

# Matrosov et al. 2005 — X-band polarimetric QPE (coastal, winter)

## TL;DR
- Matrosov, Kingsmill, Martner, Ralph; J. Hydrometeor. 6, 248–262. US west coast (Russian River mouth), NOAA HMT, **December 2003–March 2004** (winter, coastal, orographic rain).
- Ze attenuation and ZDR differential attenuation can be corrected **in near real time with ΦDP**; a gas attenuation correction scheme is proposed for long ranges.
- Polarimetric estimators using KDP + ZDR are often better than even a fixed Z-R derived from regional DSDs; deviation from gauges **~25%**. D0 estimation only for D0 > 0.75 mm.

## What it means for cynowcast
- A scenario similar to Cyprus conditions (coastal X-band, winter fronts, orography). Gas attenuation: the GAMIC file has a `gas_attenuation=0.016 dB/km` attribute → ~8 dB at 250 km (unclear whether two-way or one-way) — check whether it has been applied to `Zh`.

## Details
- Only the abstract was read; the R(KDP) coefficients were not verified in this card. Verified reference value for X-band R(KDP): Py-ART `R = 15.81·KDP^0.7992` (Brandes) — see `pyart.md`.

## Open questions
- The R(KDP, ZDR) coefficients and the ZDR attenuation correction ratio (ΔZDR/ΔΦDP) in the paper — the full text should be read.
