---
title: "Spatial and Temporal Evaluation of Radar Rainfall Nowcasting Techniques on 1,533 Events"
link: "https://doi.org/10.1029/2019WR026723"
year: 2020
kind: paper
tags: [verification, pysteps, rainymotion, large-sample, catchment, decorrelation-time]
relevance: 3
status: skimmed
---

# Imhoff et al. 2020 — Nowcasting evaluation on 1533 events

## TL;DR
- Netherlands, 12 lowland catchments (6.5–957 km²), 4 event durations, 1533 events: Rainymotion Sparse, DenseRotation, Pysteps deterministic (PS-D), Pysteps probabilistic (20 members) vs Eulerian Persistence.
- **PS-D has the longest mean decorrelation time: 25 min (1 h events), 40 min (3 h), 56 min (6 h), 116 min (24 h).** Winter (stratiform) MAE is 3 times lower than summer convective MAE; upscaling increases skill.
- **Relative to the prevailing storm direction, the skilful lead time downwind is 2 times that upwind** (in upwind areas near the domain edge, new rain "cannot be seen"). In most cases pysteps beats rainymotion.

## What it means for cynowcast
- Critical for Girne (Kyrenia): for systems arriving from the north (from the sea), Girne is not near the "upwind" edge of radar coverage (X-band range 150–250 km, reaching the Anatolian coast to the north), but systems from the south/west cross the mountains. Skill should be stratified by prevailing flow direction (EXP-TBD).
- ~25 min decorrelation for short (1 h) convective events → low expected deterministic skill at the 60 min horizon.
- PS-D configuration (described in Imhoff 2022): LK (t−3..t), AR(2), 8 cascade levels, S-PROG mask 0.1 mm/h, backward semi-Lagrangian, mean-based probability matching. PS-P: STEPS + nonparametric noise, 20 members, lead-time-dependent mask, CDF probability matching. This could be our starting configuration.

## Details
- Water Resources Research 56(8), e2019WR026723. Data archive: KNMI composite 2008–2018 (WUR dataset).
- The authors think most errors come from growth/dissipation.

## Open questions
- The paper works on catchment averages; skill for a single point (Girne) will be lower (Ebert 2004: hard to beat persistence at a point).
