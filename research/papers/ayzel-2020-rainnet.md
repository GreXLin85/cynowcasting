---
title: "RainNet v1.0: a convolutional neural network for radar-based precipitation nowcasting"
link: "https://doi.org/10.5194/gmd-13-2631-2020"
year: 2020
kind: paper
tags: [deep-learning, unet, deterministic, pretrained, dwd, rainnet]
relevance: 3
status: read
---

# RainNet (Ayzel, Scheffer, Heistermann 2020)

## TL;DR
- A U-Net/SegNet-style CNN (31.4M parameters): 4 frames (t-15..t, 5 min) → t+5 min; it reaches 60 min **recursively** in 12 steps. Input `ln(x+0.01)`, log-cosh loss.
- On DWD RY (1 km, 5 min, 900x900) it has better CSI and MAE than Rainymotion (optical flow) at the 0.125/1/5 mm/h thresholds for all lead times; it extends the effective lead time by ~10–20 min at low to moderate intensity.
- Limits: clear blurring (power loss at scales <16 km at 5 min and <32 km at 60 min); Rainymotion is better at 10–15 mm/h; it cannot learn growth/decay.

## What it means for cynowcast
- **Pretrained weights are public** (Zenodo 3630429, CC BY 4.0; see `libraries/rainnet.md`). The cheapest candidate for a deterministic zero-shot experiment → **EXP-ML2 (proposed)**.
- Our CPU measurement (a PyTorch port of the same architecture, random weights, 6 threads): one 256x256 step **0.92 s**, 12 steps (60 min) **≈11 s**, peak RSS ≈0.84 GB. The parameter count (31,380,613) matches the original exactly.
- Mismatch: the model expects 5 min steps and depth in **mm/5 min**; our 9.3 min interval still needs interpolation. Because the model is a U-Net, edges must be a multiple of 2^5=32 (256 works).
- Deterministic/blurry output → it does not give P(rain) directly; but it can enter the calibration model (EXP-ML3) as a feature.

## Details
- Data: DWD RY, May–September only; training 2006–2013 (41,988 sequences), validation 2014–2015 (5,722), verification 2016–2017 (9,626; 11 summer events).
- Training: one GPU (GTX 1080 Ti / TITAN X / P100), 10 epochs, batch 2, Adam lr 1e-4, ~72–76 hours; the authors estimate it could take ~1 year on a desktop CPU → **training from scratch on CPU is not realistic**.
- At 10/15 mm/h no model's CSI exceeds 0.31; in FSS, Rainymotion wins at 5 mm/h and windows ≥5 km.
- Ritvanen et al. (L-CNN) and fmidev/rainnet retrained RainNet in PyTorch on FMI data.

## Open questions
- How well does RainNet, trained on German summer convective data, do on Cyprus winter rain (November–March)? Keep in mind it was trained on summer data only.
- How much error comes from using 6–7 steps at 9.3 min (wrong Δt) instead of 12 recursive steps?
