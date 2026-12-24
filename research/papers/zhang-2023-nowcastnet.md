---
title: "Skilful nowcasting of extreme precipitation with NowcastNet"
link: "https://doi.org/10.1038/s41586-023-06184-4"
year: 2023
kind: paper
tags: [deep-learning, physics-informed, generative, extreme-precipitation, mrms, pretrained]
relevance: 2
status: skimmed
---

# NowcastNet (Zhang, Long et al. 2023, Nature)

## TL;DR
- A physics-informed "evolution network" (learned advection + growth/decay) + a conditional generative network; 9 frames (10 min interval = 90 min) in → up to 3 hours (18 frames × 10 min) out, ~1 km (0.01°).
- In an evaluation by 62 meteorologists, first-choice rate (posterior): US events 75.8%, China events 67.2% (abstract: "first in 71% of cases"); compared with DGMR, PySTEPS, PredRNN. Superior on CSI-neighbourhood at >16 mm/h.
- Code + pretrained weights on Code Ocean (DOI 10.24433/CO.0832447.v1).

## What it means for cynowcast
- **The 10 min step** is closer to our ~9.3 min radar interval than the 5 min of DGMR/RainNet → the best public weights for a test without interpolation. But 9 frames needs 90 min of history (10 scans for us).
- Weight sources: the Code Ocean capsule (original), HF `VioletsOleander/nowcastnet-rewritten` (the same weights with renamed keys, 140 MB), PaddleScience `.pdparams` (140 MB). See `libraries/nowcastnet-weights.md`.
- CPU cost was not measured; evaluation at 512x512, training on 256x256 crops. The weight size (~140 MB ≈ 35M parameters) is smaller than DGMR → one sample at 256x256 probably takes <20 s (to be verified).
- License unclear (the paper gives no software license) → check before commercial use.

## Details
- Data: US MRMS 2016–2020 training, 2021 test (3,500x7,000 grid, resolution halved for training); China CMA 2019-09 → 2021-03 training, April–June 2021 test. Fine-tuning for China: 2e5 iterations.
- Training: evolution 3e5 iterations (lr 1e-3), generative 5e5 iterations (lr 3e-5), batch 16. Hardware/duration not given.
- Which region's weights (US MRMS or China) are on Code Ocean was not verified.

## Open questions
- Were the Code Ocean weights trained on MRMS? Are the input scale (mm/h) and the 512 vs 256 input size flexible?
- Real run time and RAM on CPU at 256x256 with 9 input frames.
