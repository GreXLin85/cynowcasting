---
title: "Optical flow models as an open benchmark for radar-based precipitation nowcasting (rainymotion v0.1)"
link: "https://doi.org/10.5194/gmd-12-1387-2019"
year: 2019
kind: paper
tags: [optical-flow, benchmark, lucas-kanade, dis, rainymotion, baseline]
relevance: 3
status: read
---

# Ayzel, Heistermann & Winterrath 2019 — rainymotion

## TL;DR
- An open-source optical flow benchmark: the Sparse group (Shi–Tomasi corners + Lucas–Kanade + affine warping; SparseSD uses 2 images, Sparse uses 24 images ≈ 2 h) and the Dense group (DIS optical flow on t−1,t; Dense = constant-vector, DenseRotation = semi-Lagrangian).
- DWD RY (1 km, 5 min, 900×900), 11 summer events, 5–60 min: **the Dense group is best** and slightly beats DWD's operational RADVOR on CSI (the gap grows with lead time and threshold); all models beat Eulerian persistence for at least 1 h.
- Consistent with the ~30 min predictability limit for convective structures; spectral power is lost at scales <~4 km.

## What it means for cynowcast
- A cheap, strong baseline: DenseRotation (DIS + semi-Lagrangian) can be added as an alternative motion method to pysteps LK (OpenCV `DISOpticalFlow`). Part of EXP-TBD (motion comparison).
- Compute: a 1 h nowcast (12 steps, 900×900) takes 1.5–3 s for Sparse and 6–12 s for Dense (i7-2600). Not a problem on our CPU.
- However, in Imhoff 2020 pysteps (S-PROG/STEPS) beats rainymotion in most cases → keep rainymotion as a "strong baseline", not as the main engine.

## Details
- CSI thresholds 0.125, 0.25, 0.5, 1, 5 mm/h; MAE differences are smaller than CSI differences. SparseSD beats Sparse up to ~10–15 min; after that Sparse is better.
- Parameters are heuristic, not systematically optimised (Supplement S1). Code: https://github.com/hydrogo/rainymotion

## Open questions
- How DIS behaves with large displacements (e.g. >8 pixels) at a 9.3 min interval instead of 5 min; Sparse's need for 24 images (~3.7 h for us) is not practical.
