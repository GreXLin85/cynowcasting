---
title: "Calibration of Reflectivity Observations from the Weather Radar Network of Cyprus against GPM Dual-Frequency Precipitation Radar"
link: "https://ktisis.cut.ac.cy/bitstreams/c8779605-fe69-432c-874a-f5ecdd62d9bc/download"
year: 2024
kind: paper
tags: [cyprus, x-band, calibration, gpm, attenuation, wradlib, data-quality]
relevance: 3
status: read
---

# Loulli et al. 2024 (IGARSS) — calibration of the Cyprus radar network against GPM

## TL;DR
- The two **X-band dual-pol** radars of the Cyprus Department of Meteorology (Rizoelia/Larnaca = LCA, Nata/Paphos = PFO) are calibrated against GPM DPR Ku-band with volume matching, using 6 years of data.
- Without attenuation correction, the mean offset (in the GPM − ground radar direction, **the ground radar reads clearly low**): **LCA −15.96 dB (150 km range period), −14.06 dB (250 km); PFO −16.17 dB (150 km), −9 dB (250 km).**
- Attenuation is a "major error source" for rainfall estimation. Z–A (T-matrix) and wradlib forward gate-by-gate (constrained iterative) methods are tried.

## What it means for cynowcast
- **The most critical data finding:** raw DBZH values are not reliable in absolute terms (~10–16 dB low) and change over time (with maintenance/range changes). Using a fixed Z–R threshold (e.g. 0.1 mm/h) breaks the rain/no-rain split and the dBR conversion.
- Recommendation: (1) an offset table per radar and per period (or continuous bias estimation from gauges/GPM); (2) motion estimation does not need absolute calibration, but **the LCA–PFO relative offset must be equalized** before compositing the two radars; (3) X-band attenuation → signal loss behind mountains and intense cells; Girne (Kyrenia) may sit behind cells/the mountain as seen from both radars.
- There is no engineering log: the range change (150→250 km, ~October 2020) likely marks a calibration change → we should also look for break points in our archive.

## Details
- Scan: 8 PPIs, elevation 0.5°–30°, azimuth resolution 1°. Range: 150 km (Oct 2017–Sep 2020), 250 km (Oct 2020–Sep 2023).
- Number of matches: LCA 47, PFO 51 GPM overpasses. DPR Ku: 5 km horizontal, 245 km swath, 125 m vertical resolution; GPM calibration accuracy ~1 dB.
- Attenuation correction with wradlib (constraints on maximum corrected Z and maximum PIA).

## Open questions
- The calibration state of the post-2024-09 WIS2/HDF5 data we use is unknown; these offsets are for the earlier period. On current data, a quick bias check should be done with DoM/Northern Cyprus stations near Girne.
- The full title/DOI was not verified on IEEE Xplore; it was read from the CUT repository as an IGARSS 2024 paper (ISBN 979-8-3503-6032-5).
