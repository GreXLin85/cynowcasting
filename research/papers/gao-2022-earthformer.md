---
title: "Earthformer: Exploring Space-Time Transformers for Earth System Forecasting"
link: "https://arxiv.org/abs/2207.05833"
year: 2022
kind: paper
tags: [deep-learning, transformer, sevir, deterministic]
relevance: 1
status: skimmed
---

# Earthformer (Gao et al. 2022, NeurIPS)

## TL;DR
- A space-time transformer with cuboid attention; on SEVIR VIL, 13 frames (65 min) → 12 frames (60 min), 384x384 (~1 km).
- SEVIR: CSI-M 0.4419, CSI-219 0.1791, MSE 3.70e-3 (15.1M params, 257 GFLOPS); ConvLSTM 0.4185 / 527 GFLOPS, UNet 0.3593 / 33 GFLOPS, PredRNN 0.4080.
- Deterministic → blurry; used as the deterministic backbone of CasCast/PreDiff.

## What it means for cynowcast
- The input is VIL (NEXRAD vertically integrated liquid), not mm/h; 5 min interval; US convective events → not directly applicable to our data.
- The SEVIR checkpoint link in the README (`earthformer.s3.amazonaws.com/pretrained_checkpoints/earthformer_sevir.pt`) returned **HTTP 403 AccessDenied on 2026-12-12** → the weights are effectively unavailable (see `libraries/earthformer.md`).
- At 257 GFLOPS/sample it could run in a matter of seconds on a 6-core CPU, but training on CPU is not realistic. **We do not recommend it.**

## Details
- Training: V100 (16 GB), batch 64 (grad accumulation), 100 epochs, AdamW lr 1e-3.
- Code: https://github.com/amazon-science/earth-forecasting-transformer (Apache-2.0), last push 2023-07.

## Open questions
- None (out of scope).
