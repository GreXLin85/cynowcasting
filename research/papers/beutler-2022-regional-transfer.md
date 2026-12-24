---
title: "Deep Learning Approach Towards Precipitation Nowcasting: Evaluating Regional Extrapolation Capabilities"
link: "https://egusphere.copernicus.org/preprints/2022/egusphere-2022-440/"
year: 2022
kind: paper
tags: [transfer-learning, fine-tuning, trajgru, hko-7, radolan, domain-shift]
relevance: 1
status: skimmed
---

# HKO-7 → Germany transfer (Beutler, Rudolph, Goehring, Vercauteren 2022) — WITHDRAWN preprint

## TL;DR
- A TrajGRU pretrained on HKO-7 (Hong Kong) had its outer layer frozen and its two inner layers fine-tuned on DWD RADOLAN (central Germany, 480x480 km, rainy days April 2017–March 2021); 5–100 min.
- The gain is small (~2% at one weak threshold); reviewers had the "large improvement" claim removed; the preprint was **withdrawn by the authors**.

## What it means for cynowcast
- Evidence for transferring a DL model pretrained in a different climate to a new radar by fine-tuning is **weak**. The general finding in the literature (Korea Rad-cGAN, Japan, Beijing): the transfer gain is clear when target data is scarce and shrinks as data grows.
- Takeaway for us: before investing in transfer/fine-tuning, prioritise a **zero-shot DGMR/RainNet vs pysteps** comparison (EXP-ML1/2) and cheap calibration (EXP-ML3). Fine-tune only after a few months of rainy data have accumulated.

## Details
- The abstract says ConvLSTM, but the body uses TrajGRU (author correction).
- Two frontal cases (4 and 12 May 2017).

## Open questions
- For Cyprus: can UK-DGMR be fine-tuned on CPU with a few hundred Cyprus sequences (generator only, low lr)? (Generator forward pass ~19 s → ~1 min per step including backpropagation; 1,000 steps ~17 hours; not realistic.)
