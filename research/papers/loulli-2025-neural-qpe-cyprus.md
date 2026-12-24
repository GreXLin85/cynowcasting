---
title: "A Dual Neural Network Framework for Correcting X-Band Radar Reflectivity and Estimating Rainfall Using GPM DPR and Rain Gauge Observations in Cyprus"
link: "https://doi.org/10.3390/eesp2025035073"
year: 2025
kind: paper
tags: [cyprus, x-band, qpe, neural-network, z-r, rain-gauge]
relevance: 2
status: skimmed
---

# Loulli et al. 2025 (EESP) — two-stage NN QPE for Cyprus X-band

## TL;DR
- Stage 1: a feedforward NN maps volume-matched raw ground reflectivity + range + Path-Integrated Reflectivity + GPM overpass time → GPM Ku reflectivity (correction). Stage 2: corrected Z + tipping-bucket "pulse" rainfall → surface rain rate.
- 37 automatic stations (tipping-bucket), 2019–2020 hydrological year. According to the authors, the two radars **had never been used for QPE before.**
- **LCA stage 2 cannot predict values above roughly 5 mm/h; PFO cannot produce values below ~1.5 mm/h** — systematic underestimation remains.

## What it means for cynowcast
- Getting reliable absolute rain rates (mm/h) from the Cyprus X-band radars is still an unsolved problem. It is safer to run the nowcast engine **in reflectivity (dBZ) or relative dBR space** and give "rain yes/no + a rough intensity class" in the point product, leaving mm/h claims for later.
- Follow-up work (Loulli, Michaelides & Hadjimitsis, EGUsphere preprint, https://doi.org/10.5194/egusphere-2026-445): in stage 2, SVR beats classic Z–R relations, but with "moderate accuracy" and remaining underestimation. A referee report notes r² values for PFO ranging from 0.078 to −67.66.
- Related: Hanmante, Oikonomou & Haralambous (EMS2026-783, https://meetingorganizer.copernicus.org/EMS2026/EMS2026-783.html) build a Cyprus-wide mosaic from LCA+PFO with SNRh-based QC (CYGMEN project) — a hint for our QC step: drop low-SNRh gates.

## Details
- Proceedings paper (5 pages); R²/RMSE/bias are not reported as numbers, only as scatter plots.
- The authors suggest disdrometer data would be better suited for training.

## Open questions
- These studies have no station data for northern Cyprus (Girne (Kyrenia)). An independent Z–R / bias check with Northern Cyprus Meteorological Office stations is work we need to do.
