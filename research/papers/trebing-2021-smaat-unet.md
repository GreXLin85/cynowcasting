---
title: "SmaAt-UNet: Precipitation nowcasting using a small attention-UNet architecture"
link: "https://doi.org/10.1016/j.patrec.2021.01.036 (arXiv: https://arxiv.org/abs/2007.04417)"
year: 2021
kind: paper
tags: [deep-learning, unet, attention, small-model, knmi]
relevance: 2
status: read
---

# SmaAt-UNet (Trebing, Stańczyk, Mehrkanoon 2021)

## TL;DR
- UNet + CBAM attention + depthwise-separable conv: **4.11M parameters** (~24% of the original UNet's 17.27M), with almost the same score.
- KNMI (Netherlands) 1 km, 5 min; 12 frames (1 hour) in → a single frame at +30 min; 288x288 centre crop.
- On the NL-50 test (0.5 mm/h): persistence MSE 0.0248 / CSI 0.493, UNet 0.0122 / 0.658, SmaAt-UNet 0.0122 / 0.647.

## What it means for cynowcast
- **No public pretrained weights** (the dataset is requested by email; `weight/` in the OneScience HF repo is empty). Not a zero-shot option.
- Because it is small, it is one of the best architectures for **training on CPU with our own/small data** → a candidate architecture for EXP-ML4 (proposal) (our 0.49M TinyUNet measurement: 256x256 forward pass 0.06 s; a batch-8 @128² training step ~1 s).
- Trained for a single lead time (+30 min); 0–60 min needs multi-channel output or separate models.

## Details
- Data: KNMI 2016–2019 (~420k images), training 2016–2018, test 2019; NL-50 (≥50% rainy pixels) ~4 GB, NL-20 ~16.5 GB.
- Training: one RTX 2070 Super (8 GB), ≤200 epochs, early stopping 15.
- Repo warning: older versions computed HSS halved (needs ×2) → the paper's HSS values around 0.32 are actually ~0.65.
- Code: https://github.com/HansBambel/SmaAt-UNet (the GitHub API license field is empty → license unclear).

## Open questions
- The license is not clear; check it before copying the code (writing the architecture ourselves is easy).
