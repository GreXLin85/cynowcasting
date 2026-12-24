---
title: "Machine Learning for Precipitation Nowcasting from Radar Images"
link: "https://arxiv.org/abs/1912.12132"
year: 2019
kind: paper
tags: [deep-learning, unet, classification, mrms, google]
relevance: 2
status: read
---

# Google UNet (Agrawal et al. 2019)

## TL;DR
- Frames nowcasting as **classification**: 4 classes ([0,0.1), [0.1,1), [1,2.5), ≥2.5 mm/h), 1 hour ahead, on MRMS 1 km / 2 min.
- Input: 7 frames over 1 hour (10 min apart) stacked as channels; 256x256 km tiles, oversampled so that 80% contain at least one rainy pixel.
- At 1 hour it has better precision/recall than optical flow, persistence and HRRR (PR curves; no numbers in the text); at a ~5 hour horizon HRRR is better.

## What it means for cynowcast
- Our product output is also class/threshold based (P(R>0.1 mm/h)) → learning the **threshold-exceedance probability directly instead of regression** is the right design. EXP-ML3 (LightGBM calibration) and a possible EXP-ML4 (small UNet) should learn threshold classes with cross-entropy.
- No public weights; the training data is 2 years of MRMS (which we don't have) → we take the architecture idea, not the model.

## Details
- Data July 2017–July 2019; 2018 for training, half-years of 2017/2019 for testing.
- 7 down + 7 up blocks, 3x3 conv, 2x2 max-pool, ADADELTA, cross-entropy, TF 1.0.

## Open questions
- None.
