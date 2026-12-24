---
title: "PreDiff: Precipitation Nowcasting with Latent Diffusion Models"
link: "https://arxiv.org/abs/2307.10422"
year: 2023
kind: paper
tags: [deep-learning, diffusion, latent-diffusion, sevir, knowledge-alignment]
relevance: 1
status: skimmed
---

# PreDiff (Gao et al. 2023, NeurIPS)

## TL;DR
- Latent diffusion (Earthformer-UNet denoiser) + guidance by "knowledge alignment" (a physical constraint, e.g. mean rain intensity).
- SEVIR (128x128, 7 → 6 frames, 10 min): PreDiff FVD 33.05, CRPS 0.0246, CSI 0.4100, CSI-pool16 0.6244; Earthformer FVD 690.7 / CSI 0.4419; DGMR FVD 485.2 / CSI 0.2675.
- 220.5M parameters; A10G (24 GB) GPUs.

## What it means for cynowcast
- The weights can be downloaded with the repo script (https://github.com/gaozhihan/PreDiff, Apache-2.0), but they are for SEVIR VIL, 128x128 and 10 min; they don't fit our data type.
- A 220M-parameter diffusion model with multi-step sampling → an ensemble is not real-time on CPU. **We do not recommend it**; we only note the "knowledge alignment" idea (steering the output toward a physical constraint).

## Details
- Input 7 frames (70 min), output 6 frames (60 min), latent 16x16x4.
- PreDiff-KA (knowledge alignment) FVD 34.18.

## Open questions
- None.
