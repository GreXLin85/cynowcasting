---
title: "MetNet: A Neural Weather Model for Precipitation Forecasting"
link: "https://arxiv.org/abs/2003.12140"
year: 2020
kind: paper
tags: [deep-learning, metnet, satellite, probabilistic, categorical, google]
relevance: 1
status: skimmed
---

# MetNet (Sønderby et al. 2020)

## TL;DR
- 1024x1024 km context (MRMS + 16 GOES-16 channels + static features), with a 64x64 km target in the centre; up to 8 hours.
- Output: a 512-bin (0.2 mm/h) **categorical probability distribution** → directly calibrated probabilities.
- On F1 it beats HRRR up to ~400 min at 0.2 mm/h and up to ~440 min at 1 mm/h; it beats optical flow and persistence across all 480 min. 225M parameters, up to 256 TPUs, 1.72M training samples.

## What it means for cynowcast
- No weights, US-specific, TPU scale → **we cannot use it**.
- Idea: give lead time as an input, predict all leads in parallel with one model, and make the output a categorical distribution → the same approach as the "lead_time" feature in the LightGBM calibration model (EXP-ML3).

## Details
- Input is 90 min of history at 15 min intervals; when resolution doubles, MetNet's cost grows ~4x (NWP ~8x).
- Training data January 2018–July 2019.

## Open questions
- None.
