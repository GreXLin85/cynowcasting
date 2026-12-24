---
title: "openclimatefix/skillful_nowcasting — DGMR PyTorch implementation + HF weights"
link: "https://github.com/openclimatefix/skillful_nowcasting ; https://huggingface.co/openclimatefix/dgmr"
year: 2022
kind: library
tags: [pretrained, dgmr, pytorch, huggingface, reimplementation]
relevance: 2
status: read
---

# skillful_nowcasting (Open Climate Fix DGMR port)

## TL;DR
- A PyTorch Lightning reimplementation of DGMR (MIT, 301★, active: last push 2026-12-07); `pip install dgmr`.
- HF weights: `openclimatefix/dgmr` (pytorch_model.bin 394 MB; config: 18 steps, 256 output, latent 768, context 384), plus `dgmr-generator` (215 MB), `-sampler` (42.3M), `-discriminator` (44.8M), `-context-conditioning-stack`, `-latent-conditioning-stack`.
- **Critical warning (README): "currently weights trained on the sample dataset"** → not the official DeepMind weights, but trained on a small sample dataset; quality is undocumented (the HF model card is empty).

## What it means for cynowcast
- For zero-shot skill, **prefer the DeepMind TF-Hub snapshot** (see `dgmr-tfhub.md`). This repo is useful for (a) measuring CPU time/RAM in PyTorch and (b) a later fine-tuning trial.
- Our measurement (random weights, `DGMR(forecast_steps=18, output_shape=256, latent_channels=768, context_channels=384)`, torch CPU, 6 threads, Py3.12): generator **53.6M params, 19.1 s per sample, peak RSS 926 MB**.
- HF also has a UK data mirror `openclimatefix/nimrod-uk-1km` (~1 TB; only the sample subset is streamable) and `openclimatefix/mrms`.

## Details
```python
from dgmr import DGMR
model = DGMR.from_pretrained("openclimatefix/dgmr")   # sample-data weights
```
- Input tensor (B, T=4, C=1, H, W).

## Open questions
- Is there a community script that converts the DeepMind TF weights to the PyTorch model? (Search the issues.) If so, the TF dependency goes away.
