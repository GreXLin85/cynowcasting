---
title: "Ground clutter characterization and elimination in mountainous terrain"
link: "https://iris.polito.it/handle/11583/1411995"
year: 2002
kind: paper
tags: [clutter, qc, texture-filter, wradlib, complex-terrain]
relevance: 3
status: skimmed
---

# Gabella & Notarpietro 2002 — Texture-based clutter filter

## TL;DR
- Proc. ERAD 2002 ("Use of radar observations in hydrological and NWP models", Copernicus, Katlenburg-Lindau, pp. 305–311). Simple and fast texture-based removal of residual clutter that can be applied **a posteriori** to polar or Cartesian data.
- Tested with Doppler and non-Doppler radar over a 180×150 km² region of complex orography; in clear air ~50% of the clutter averages >13 dBZ. "Absolutely necessary" for non-Doppler after the static map, and satisfactory for Doppler too.
- wradlib `classify.filter_gabella` implements this method (Loulli 2025 also used it on Cyprus X-band data).

## What it means for cynowcast
- The primary non-static clutter filter for Cyprus data, which has no RHOHV. Suitable for the slopes of the Beşparmak (Kyrenia) range and Troodos + sea clutter (anaprop). Order of application: DBZH (GAMIC Doppler-filtered) → `filter_gabella` → `despeckle` → PBB mask.

## Details
- Algorithm (from the wradlib 2.9.8 source):
  1. **Echo continuity (filter_gabella_a):** for each pixel, the number of neighbours in a `wsize×wsize` window that are more than `tr1` dB lower than the centre; if this count is smaller than `n_p`... (clutter1 = `ntr1 < n_p`). Clutter is typically isolated and "spiky", so it contrasts strongly with its neighbours.
  2. **Area/circumference (filter_gabella_b):** the area/perimeter ratio of connected regions above the threshold (`thrsnorain`); if the ratio is `< tr2` (thin, small objects), clutter2.
  3. Result `clutter1 | clutter2`.
- Defaults: `wsize=5, thrsnorain=0.0, tr1=6.0, n_p=6, tr2=1.3, rm_nans=True, radial=False, cartesian=False`.
  ```python
  clmap = wrl.classify.filter_gabella(dbz.values, wsize=5, thrsnorain=0., tr1=6., n_p=6, tr2=1.3)
  ```

## Open questions
- Is `wsize=5` (500 m × 5 deg) right for X-band with 100 m gates? At high resolution, convective cell edges may give false positives → tune `wsize` and `tr1` on a set of dry/rainy days.
- Is it enough for sea clutter (winter anaprop)? A clutter frequency map (statistics from dry days) may also be needed.
