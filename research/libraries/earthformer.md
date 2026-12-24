---
title: "amazon-science/earth-forecasting-transformer (Earthformer)"
link: "https://github.com/amazon-science/earth-forecasting-transformer"
year: 2022
kind: library
tags: [transformer, sevir, pretrained-unavailable, pytorch]
relevance: 1
status: skimmed
---

# Earthformer repo

## TL;DR
- Apache-2.0, 479★, last push 2023-07 (unmaintained). The README lists SEVIR/ENSO/EarthNet checkpoints on S3.
- **2026-12-12 check: `https://earthformer.s3.amazonaws.com/pretrained_checkpoints/earthformer_sevir.pt` → HTTP 403 AccessDenied.** The weights are effectively unreachable.
- Alternative: the CasCast repo provides its own Earthformer (SEVIR) checkpoint on Google Drive.

## What it means for cynowcast
- SEVIR VIL ≠ our mm/h, and the weights are unreachable → **we don't use it**.

## Details
- Install instructions pin torch 1.12/1.13 + CUDA; compatibility with Py3.12 is unclear.

## Open questions
- None.
