---
title: "DiffCast: A Unified Framework via Residual Diffusion for Precipitation Nowcasting"
link: "https://openaccess.thecvf.com/content/CVPR2024/html/Yu_DiffCast_A_Unified_Framework_via_Residual_Diffusion_for_Precipitation_Nowcasting_CVPR_2024_paper.html"
year: 2024
kind: paper
tags: [deep-learning, diffusion, residual, sevir]
relevance: 1
status: skimmed
---

# DiffCast (Yu et al. 2024, CVPR)

## TL;DR
- Adds "temporal residual diffusion" to any deterministic backbone (PhyDNet, SimVP, Earthformer...) to model stochastic small-scale variability.
- Claims SOTA on four public radar datasets (SEVIR, MeteoNet, Shanghai, CIKM); no numbers in the abstract.
- A pretrained DiffCast_PhyDNet (SEVIR 128x128) is on Google Drive.

## What it means for cynowcast
- Code https://github.com/DeminYu98/DiffCast (**GPL-3.0** → embedding the code in the product brings license obligations). The SEVIR weights do not fit our data; GPU diffusion. **We do not recommend it.**

## Details
- CVPR 2024 pp. 27758–27767; arXiv 2312.06734.

## Open questions
- None.
