---
title: "CasCast: Skillful High-resolution Precipitation Nowcasting via Cascaded Modelling"
link: "https://proceedings.mlr.press/v235/gong24a.html (arXiv: https://arxiv.org/abs/2402.04290)"
year: 2024
kind: paper
tags: [deep-learning, diffusion, cascaded, extreme-precipitation, sevir]
relevance: 1
status: skimmed
---

# CasCast (Gong et al. 2024, ICML)

## TL;DR
- A cascade of a deterministic part (Earthformer, mesoscale) + a diffusion transformer in latent space (CasFormer, small-scale stochastic detail).
- On three radar datasets, improvements of "up to 91.8%" over the baseline for regional extreme rain (the abstract does not name the metric).
- Authors: moving to another region/radar requires retraining.

## What it means for cynowcast
- Weights are on Google Drive (Earthformer, autoencoder, CasFormer; **SEVIR** only). Code on GitHub `OpenEarthLab/CasCast` (license field empty).
- SEVIR VIL + GPU diffusion → not suitable for us. The idea: a split into "deterministic backbone + stochastic residual"; our equivalent is already pysteps extrapolation + stochastic perturbation (STEPS).

## Details
- PMLR 235:15809–15822.

## Open questions
- None.
