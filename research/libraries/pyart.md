---
title: "Py-ART — The Python ARM Radar Toolkit"
link: "https://github.com/ARM-DOE/pyart"
year: 2026
kind: library
tags: [radar-qc, dual-pol, attenuation, kdp, qpe, comparison]
relevance: 2
status: skimmed
---

# Py-ART (arm_pyart)

## TL;DR
- ARM's general-purpose radar library (Helmus & Collis 2016, JORS 4:25, https://doi.org/10.5334/jors.119): reading, GateFilter, dealiasing, PHIDP/KDP processing, attenuation, QPE, gridding.
- The PyPI package name is **`arm_pyart`**, current version **2.3.0**, `Requires-Python >=3.11`, with manylinux cp311–cp313 wheels (Cython extensions; no compiling needed).
- GAMIC reader `pyart.aux_io.read_gamic`, ODIM `pyart.aux_io.read_odim_h5`; xradar bridge `pyart.xradar.Xradar` / `to_pyart_radar`.

## What it means for cynowcast
- The main chain will be wradlib; Py-ART is for **comparison and dual-pol helpers**: `est_rain_rate_kdp`, `est_rain_rate_a`, `calculate_attenuation_zphi`, `kdp_vulpiani/kdp_maesaka/kdp_schneebeli`. In particular, its per-band default coefficient tables are a ready starting point for X-band.
- Heavy dependencies (cartopy is optional, etc.); within the CPU/4 GB limit, use it only in offline experiments.

## Details
- `pyart/retrieve/qpe.py` (main branch, verified):
  - `est_rain_rate_z(radar, alpha=0.0376, beta=0.6112, ...)` (R = alpha·Z^beta)
  - `est_rain_rate_kdp(radar, alpha=None, beta=None, ...)`; band table `_coeff_rkdp_table()` (R = alpha·KDP^beta):
    - S: (50.70, 0.8500) "Beard and Chuang"; C: (29.70, 0.8500) "Beard and Chuang"; **X: (15.81, 0.7992) "Brandes"**
  - `est_rain_rate_a(radar, ...)`; `_coeff_ra_table()` (R = alpha·A^beta, 10 °C):
    - S: (3100.0, 1.03) Ryzhkov 2014; C: (250.0, 0.91) Diederich 2015; **X: (45.5, 0.83) Diederich 2015**
  - `est_rain_rate_zkdp`, `est_rain_rate_za`, `est_rain_rate_hydro`, `ZtoR(radar, ref_field='reflectivity', a=300, b=1.4, ...)` (NWS WSR-88D default).
- `pyart.correct`: `calculate_attenuation`, `calculate_attenuation_philinear`, `calculate_attenuation_zphi`, `phase_proc_lp`, `despeckle_field`, `dealias_region_based`, `GateFilter`.
- `pyart.retrieve`: `kdp_maesaka`, `kdp_schneebeli`, `kdp_vulpiani`.

## Open questions
- Does `read_gamic` give the same time/scale as xradar on the Cyprus files? (The LCA +2 hour problem should also show up in Py-ART.)
- How well do the `calculate_attenuation_zphi` X-band defaults (a_coef, beta) suit Cyprus? Compare with wradlib ZPHI.
