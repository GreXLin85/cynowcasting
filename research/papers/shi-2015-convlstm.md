---
title: "Convolutional LSTM Network: A Machine Learning Approach for Precipitation Nowcasting"
link: "https://arxiv.org/abs/1506.04214"
year: 2015
kind: paper
tags: [deep-learning, convlstm, rnn, hko]
relevance: 1
status: read
---

# ConvLSTM (Shi et al. 2015, NeurIPS)

## TL;DR
- An encoder-forecaster that replaces the LSTM's matrix multiplications with convolutions; the "first DL" reference for radar nowcasting.
- HKO (Hong Kong) 97 rainy days (2011–2013), 6 min, downscaled to 100x100; 5 frames → 15 frames (90 min).
- Mean over 15 steps at 0.5 mm/h: ConvLSTM CSI 0.577 / FAR 0.195 / POD 0.660; ROVER (optical flow) CSI 0.516–0.522; FC-LSTM 0.286.

## What it means for cynowcast
- Historical context; no public weights, very small data and 100x100 (≈3.3 km) resolution. Training on CPU is possible, but RNNs are slower and blurrier than UNet. **We do not use it directly.**
- The "persistence/optical-flow vs DL" comparison protocol (CSI/FAR/POD, 0.5 mm/h) can also be used in our evaluation.

## Details
- 8,148 training / 2,037 val / 2,037 test sequences; 2 layers × 64 hidden, 3x3 kernel, patch 2.
- Rainfall-MSE: ConvLSTM 1.420, ROVER 1.684–1.712.

## Open questions
- None.
