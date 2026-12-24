---
title: "Effects of propagation conditions on radar beam-ground interaction: impact on data quality"
link: "https://doi.org/10.5194/adgeo-2-201-2005"
year: 2005
kind: paper
tags: [beam-blockage, clutter, anaprop, quality-index, refractivity, complex-terrain]
relevance: 2
status: skimmed
---

# Fornasiero et al. 2005 — Propagation conditions, clutter/blockage and a quality index

## TL;DR
- Fornasiero, Alberoni, Amorati, Ferraris, Taruffi; Advances in Geosciences 2, 201–208 (ARPA-SIM, Po Valley/Apennines).
- A refractivity profile is taken from the nearest radiosonde to build a **"dynamic map"**: both the declutter base area and **the elevations at which beam blockage correction is applied** come from this map. Tested on a summer anaprop case and a winter event; gauge scores are better than with a static clear-air map + vertical continuity test — the gain comes mainly from choosing the "optimal" elevation map.
- Finally, a data quality index (QI) is introduced.

## What it means for cynowcast
- Elevation selection (lowest usable beam) should **not be static but depend on propagation conditions**: in winter, ducting over the sea can increase PBB in the Girne (Kyrenia) direction. First version: static 4/3 Earth; later, a dynamic `ke` from NWP/radiosonde refractivity.

## Details
- In wradlib, the `ke` parameter (`georef.bin_altitude(..., ke=4/3)`) can be made dynamic to recompute PBB (cheap to compute; the DEM is sampled to polar once).

## Open questions
- The nearest radiosonde station in Cyprus (Athalassa/Nicosia (Lefkoşa)?) and the distribution of the winter refractivity gradient.
