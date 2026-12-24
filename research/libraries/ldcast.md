---
title: "LDCast (MeteoSwiss/ldcast) code and Zenodo models"
link: "https://github.com/MeteoSwiss/ldcast ; https://doi.org/10.5281/zenodo.7780914"
year: 2023
kind: library
tags: [pretrained, diffusion, ldcast, meteoswiss, pytorch]
relevance: 1
status: read
---

# LDCast code and weights

## TL;DR
- Code is Apache-2.0 (147★, last push 2023-07). The Zenodo 7780914 license is **CC BY-NC-SA 4.0** (no commercial use).
- Files: `ldcast-models.zip` 4.94 GB, `ldcast-datasets.zip` 2.92 GB, demo 0.56 MB.
- README: "a GPU is recommended; on CPU a single ensemble member takes ~10 min or more" (a few min on a V100).

## What it means for cynowcast
- A 5 GB download (~1/3 of our 16 GB free disk) + ≥10 min per member on CPU + an NC license → **we avoid it**. It is a reference only for its calibration/rank-histogram comparison method.

## Details
- API: `R_past` (4, H, W), H/W a multiple of 32; `ForecastDistributed` for multiple GPUs.

## Open questions
- None.
