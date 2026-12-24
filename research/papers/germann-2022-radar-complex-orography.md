---
title: "Weather Radar in Complex Orography"
link: "https://doi.org/10.3390/rs14030503"
year: 2022
kind: paper
tags: [orography, beam-blockage, clutter, compositing, vpr, nowcasting, review]
relevance: 3
status: skimmed
---

# Germann et al. 2022 — Weather radar in complex orography (review)

## TL;DR
- A review based on MeteoSwiss experience: site selection, clutter, beam shielding, VPR, compositing, nowcasting and warnings.
- **Partial shielding can be corrected (if the blockage fraction is well known); with total shielding the next elevation up is used.** QPE is a weighted combination of all sweeps above each ground pixel, weighted by height, shielding and distance.
- The crossover where Lagrangian extrapolation beats NWP is **2.5–3 h** in the central Alps (depending on rain type and scale).

## What it means for cynowcast
- A template answer to "which radar, which elevation?" for Girne (Kyrenia): for each pixel, combine all sweeps from LCA and PFO with quality weights (blockage fraction, beam height, distance, attenuation indicator). Aim for this approach instead of a simple "max composite" (EXP-TBD: compositing).
- Blockage + VPR are the dominant QPE uncertainties once clutter is removed; if low sweeps are blocked north of the mountains, a higher sweep may miss shallow winter rain in the mountain's shadow (overshooting).
- Mountain clutter can be as strong as a storm; a small clutter patch produces false alarms → a static + dynamic clutter mask is required for the Beşparmak (Kyrenia) ridge.

## Details
- Swiss scanning: 20 elevations / 5 min (interleaved half volumes), products at 1 km / 2.5 min; range 246 km. A 1° beam is ~2 km wide at 115 km.
- TRT cell tracking: location uncertainty from the std of the motion vectors over the last 3 time steps; 906 flash warnings in 2021.
- Wet radome: a rise of >1.5 dB in the noise floor was seen with a passing hail cell — monitoring the wet radome matters for X-band.
- Requirements: >100 dB dynamic range, ~1 dB reflectivity stability, 0.2 dB ZDR.

## Open questions
- The Cyprus radars have 8 elevations and a volume interval of ~9.3 min; much sparser than Switzerland's 2.5 min updates — the temporal interpolation strategy needs separate study.
