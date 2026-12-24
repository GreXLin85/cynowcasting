---
title: "Quality-based compositing of weather radar derived precipitation"
link: "https://doi.org/10.1002/met.1812"
year: 2020
kind: paper
tags: [compositing, quality-index, qpe, imgw]
relevance: 3
status: skimmed
---

# Jurczyk, Szturc, Ośródka 2020 — QI-based composite

## TL;DR
- Meteorol. Appl. 27 (online June 2019). Compares techniques that use the QI map as the criterion in a radar rainfall composite (maximum-QI selection and QI-weighted mean) against the classic "maximum rainfall" and "nearest radar".
- Proposed method: **a weighted mean that uses a combination of the QI value + radar distance as the weight**; found **most suitable** by gauge verification and by assessing seams/contamination in long-term accumulations.

## What it means for cynowcast
- A direct recipe for the two-radar Cyprus composite: `R_comp = Σ w_i R_i / Σ w_i`, `w_i = f(QI_i, d_i)`. wradlib `comp.compose_weighted(radargrids, qualitygrids)` implements this (embed the QI·distance term in the qualitygrid).
- A "maximum" composite (common for visualisation) creates seams if LCA's calibration offset differs → don't use it.

## Details
```python
import wradlib as wrl
comp = wrl.comp.compose_weighted([R_lca, R_pfo], [qi_lca * g(d_lca), qi_pfo * g(d_pfo)])
```
- The exact form of the weight function (how QI and distance are combined) is not in the abstract.

## Open questions
- The distance weight form in the full text; the seamlessness criterion.
