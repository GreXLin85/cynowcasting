---
title: "Calibration of Two X-Band Ground Radars Against GPM DPR Ku-Band"
link: "https://doi.org/10.3390/rs17101712"
year: 2025
kind: paper
tags: [cyprus, x-band, calibration, gpm, beam-blockage, melting-layer, scan-strategy]
relevance: 3
status: skimmed
---

# Loulli et al. 2025 (Remote Sensing) — calibration of two X-band radars against GPM

## TL;DR
- LCA (Rizoelia) and PFO (Nata), October 2017–May 2023; volume matching thresholds and data filtering schemes are compared.
- **Excluding reflectivities below and inside the melting layer, with a 250 m buffer, gives consistent results for both radars.** The wet 2019–2020 hydrological year is consistent; in low-rain years there is not enough data.
- Final offsets for stable periods: **LCA −18.7 dB (2018–19), −19.9 dB (2019–20); PFO −19.8 dB (2019–20), −9.1 dB (2022–23).**

## What it means for cynowcast
- Direct information on Cyprus radar operations: **a volume scan takes ~3 min, and the gap between volumes is 5–10 min** (consistent with the ~9.3 min we observe). LCA became operational in October 2017, PFO in January 2018. They are shut down in the dry season and maintained about every 3 months → expect **data gaps in summer and calibration jumps after maintenance**.
- Beam blockage: the cumulative blockage fraction per beam was computed with the Bech et al. method + SRTM GL1 30 m DEM; for PFO, gates with blockage >0.5 were excluded. **We should apply the same method (wradlib `qual.beam_block_frac` + SRTM) to the azimuths towards Girne (Kyrenia)** — how much the Beşparmak (Kyrenia) range cuts the 0.5° beam of LCA and PFO is a first-order question for us.
- No attenuation correction was applied (the authors say it should be event- and radar-specific).

## Details
- Scan: 8 PPIs (lowest 0.5°, highest 30°), azimuth 1°, range 150 km (Oct 2017–May 2020) → 250 km (Nov 2020–May 2023).
- Variables: ZH, ZV, ZDR, ΦDP, KDP, VH, VV, SNRH, SNRV, UZH, UZV, WH, WV (ODIM equivalents DBZH, ZDR, PHIDP, KDP, VRADH, SNR…).
- Mean biases of the selected schemes are within ±0.6 dBZ (e.g. LCA scheme G +0.034, PFO scheme D −0.387 dBZ).
- The PFO site is described as "more rugged" and more exposed to heavy rain; Troodos/Beşparmak are not discussed specifically.

## Open questions
- Radar coordinates/altitudes and beam width are in Table 1 (could not be read) — take them directly from the ODIM `where` group.
- The IGARSS 2024 offsets in the paper (−14…−16 dB) and the ones here (−18.7…−19.9 dB) come from different schemes; the sign convention and which value to use must be checked carefully.
