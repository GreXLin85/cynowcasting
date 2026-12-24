---
title: "Probability calibration for precipitation nowcasting"
link: "https://arxiv.org/abs/2510.00594"
year: 2025
kind: paper
tags: [calibration, post-processing, probability, temperature-scaling, lead-time]
relevance: 3
status: skimmed
---

# Nowcast probability calibration (Kurki, Cabrera, Karanko 2025; NeurIPS 2025 CCAI workshop)

## TL;DR
- Standard ECE misses miscalibration in **ordered classes** such as rain thresholds → proposes **ETCE (expected thresholded calibration error)**.
- Adapts computer vision post-processing methods (temperature scaling variants) to nowcasting; the best is **lead-time-conditioned "selective scaling"**: it reduces the base model's calibration error by up to 23.5% without lowering forecast quality.
- No code link.

## What it means for cynowcast
- Our product metric is P(R>threshold) → calibration must be **per threshold and conditioned on lead time**; a single global isotonic/Platt is not enough. EXP-ML3 design: `lead_time` + threshold as inputs to LightGBM (or logistic regression); evaluate with reliability diagram + Brier + ETCE.
- In the low-data regime, temperature scaling (1–2 parameters per lead) is a more robust start than LightGBM; switch to LightGBM as data accumulates.

## Details
- Only the arXiv abstract was read; which base model was used (Vaisala NWM?) and the numerical tables were not verified.

## Open questions
- Take the exact definition of selective scaling and the ETCE formula from the full text.
