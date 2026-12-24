---
title: "Quality index scheme for quantitative uncertainty characterization of radar-based precipitation"
link: "https://doi.org/10.1002/met.230"
year: 2011
kind: paper
tags: [quality-index, compositing, qpe, uncertainty, imgw]
relevance: 3
status: skimmed
---

# Szturc, Ośródka, Jurczyk 2011 — Quality Index (QI) scheme

## TL;DR
- Meteorol. Appl. 18, 407–420 (online 2010). A pixel-based **quality index** for radar products: quality factors are chosen, and the QI for each is set with regressions derived from gauge–radar differences. They are then combined with weights into **a single total QI**.
- The QI field is attached to the product and can be used to produce the rain field as percentiles of a probability distribution.
- IMGW (Poland) RADVOL-QC/BALTRAD `pl.imgw.detector.qi_total` is the operational counterpart of this line of work.

## What it means for cynowcast
- A framework for compositing and uncertainty: our factors = **CBB (blockage)**, **beam height / difference from the freezing level**, **range** (beam width), **clutter flag**, **attenuation (PIA)**, calibration confidence. The QI can serve both as the composite weight and as the nowcast initial uncertainty (ensemble perturbation amplitude).

## Details
- Suggested simple implementation (our design, not from the paper):
  ```python
  qi_bb   = np.clip(1 - cbb / 0.5, 0, 1)                 # CBB>=0.5 -> 0
  qi_h    = np.clip((fl_m - beam_top_m) / 1000 + 1, 0, 1) # penalty for beam rising above the freezing level
  qi_r    = np.clip(1 - r_km / 200, 0, 1)
  qi_tot  = qi_bb * qi_h * qi_r                          # multiplicative (like the BALTRAD QCOMP recommendation)
  ```
- The paper's factor list and weight values were not read for this work.

## Open questions
- Can regression-based QI calibration be done when gauge density is low? (Access to Northern Cyprus gauges?)
