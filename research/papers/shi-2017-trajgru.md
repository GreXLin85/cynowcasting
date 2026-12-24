---
title: "Deep Learning for Precipitation Nowcasting: A Benchmark and A New Model"
link: "https://arxiv.org/abs/1706.03458"
year: 2017
kind: paper
tags: [deep-learning, trajgru, convgru, benchmark, hko-7, balanced-loss]
relevance: 1
status: read
---

# TrajGRU + HKO-7 (Shi et al. 2017, NeurIPS)

## TL;DR
- TrajGRU: a ConvGRU with location-variant (learned flow) connections; the HKO-7 benchmark (2009–2015, 480x480, 6 min, 812/50/131 rainy days).
- 5 → 20 frames (2 hours), mean CSI (0.5/2/5/10/30 mm/h): TrajGRU offline 0.553/0.476/0.375/0.284/0.186; ROVER+linear 0.476/0.409/0.315/0.215/0.107; last frame 0.402/0.327/0.240/0.157/0.069.
- Proposes a **balanced loss** (B-MSE/B-MAE; weights 1/2/5/10/30 for <2/2–5/5–10/10–30/≥30 mm/h) and **online fine-tuning** (AdaGrad).

## What it means for cynowcast
- No public weights (code: https://github.com/sxjscience/HKO-7, MIT, MXNet — no longer maintained).
- Two useful ideas for us: (1) if we train a small model, a loss weighted by rain intensity; (2) **online fine-tuning**: update the model incrementally as data builds up (in HKO-7, online tuning gives a small but consistent gain at every threshold, e.g. CSI@30 0.1856→0.1933).
- For TrajGRU's HKO-7 → Germany transfer, see `beutler-2022-regional-transfer.md`.

## Details
- B-MSE: TrajGRU 5816 (offline) / 5589 (online), ROVER 10945–11651, last frame 15274.
- Batch 4 (RNN), Adam lr 1e-4; 3 layers with 64/192/192 filters.

## Open questions
- None.
