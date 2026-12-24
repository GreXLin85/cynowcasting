---
title: "Radar-based quantitative precipitation estimation over Mediterranean and dry climate regimes"
link: "https://doi.org/10.1029/2006JD008206"
year: 2007
kind: paper
tags: [qpe, mediterranean, israel, gauge-adjustment, z-r, c-band]
relevance: 2
status: skimmed
---

# Morin & Gabella 2007 — radar QPE in Mediterranean/dry regimes in Israel

## TL;DR
- Morin & Gabella, J. Geophys. Res. 112, D20108. Radar rainfall depth estimation in Israel (Mediterranean → dry transition) for rain spells (consecutive rainy days); Shacham C-band radar (31.99N 34.90E, 42 m ASL, ~23 m tower; near Tel Aviv airport).
- Gauge-adjustment methods are compared over eleven independent 20×20 km² verification areas representing climate/topography/radar distance. **WR and WMR (range-dependent) adjustments are better than the standard bulk adjustment**, with WMR slightly better.
- Z-R: a conference paper by the same authors (Gabella & Morin, "Comparing TRMM and ground-based radar observations in Israel… March 2003", AMS) clearly states that **(Z/300) = R^1.5** was used; the Z-R in the 2007 paper could not be confirmed from the full text.

## What it means for cynowcast
- The closest related study for Eastern Mediterranean winter rain. Lesson: **range-dependent bias** (overshooting + VPR) matters more than a single-factor correction. For us: range/beam height should enter the QI in the composite; if gauges are available (Northern Cyprus / Cyprus AWS), use a range-dependent adjustment.
- At Shacham, a 1 deg beam is at ~2700 m at 110 km and a 1.6 deg beam at ~3700 m; with the 2nd elevation, QPE at 110 km is "not feasible" (overshooting). PFO only seeing Girne (Kyrenia) at 2.2 deg (4.6 km) causes the same problem.

## Details
- Gabella & Morin paper (studio.m-anage.com/ams/pdfpapers/154666.pdf): relative to TRMM PR, the correction factor at 1 deg elevation is **~7 dB/decade** (per log-range); large range-dependent underestimation at 1.6 deg. A Cyprus C-band study (Gabella et al. 2006a), February 2002–2003, 4 overpasses, shows a similar negative slope.

## Open questions
- The exact Z-R and WMR formulation in the 2007 paper (full text 403, could not be read).
