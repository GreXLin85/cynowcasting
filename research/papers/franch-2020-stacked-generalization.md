---
title: "Precipitation Nowcasting with Orographic Enhanced Stacked Generalization: Improving Deep Learning Predictions on Extreme Events"
link: "https://www.mdpi.com/2073-4433/11/3/267"
year: 2020
kind: paper
tags: [deep-learning, ensemble, stacking, orography, trajgru, taasrad19]
relevance: 2
status: skimmed
---

# Orographic stacked generalization (Franch et al. 2020, Atmosphere)

## TL;DR
- On TAASRAD19 (Trentino, Alps; >9 years, 894,916 time steps): 4 TrajGRUs (each trained for a different rain threshold) + a CNN that stacks them using **orography features**.
- The stacked model roughly **doubles** skill at extreme rain rates compared with the members/mean; it beats the members in all regimes; at extremes it ties Lagrangian persistence, and in low regimes it is better.
- The first 6 years train the members, the next 3 years train the stacking model.

## What it means for cynowcast
- Because of the orography of the Beşparmak (Kyrenia) range, the idea of a second stage (stacking/post-processing) that learns **static orography/beam-blockage features** carries straight over to EXP-ML3: give LightGBM features for elevation, slope, orography relative to wind direction, and beam-blockage fraction.
- Caveat: they used separate, long (3 years) data for stacking → we will need months of data accumulation; start with a low-complexity (few-feature) model.

## Details
- Dataset paper: Franch et al. 2020, Scientific Data, doi:10.1038/s41597-020-0574-8.
- Numerical CSI tables were not read in this review (abstract/introduction only).

## Open questions
- How much do the orography features contribute? Check the ablation results in the full text.
