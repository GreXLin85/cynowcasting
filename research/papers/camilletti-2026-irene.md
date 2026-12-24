---
title: "IRENE: A Convolutional GRU Ensemble Model for Radar Precipitation Nowcasting over Italy"
link: "https://arxiv.org/abs/2609.17175"
year: 2026
kind: paper
tags: [deep-learning, convgru, ensemble, crps, gan, italy, mediterranean]
relevance: 2
status: skimmed
---

# IRENE (Camilletti, Franch, Tomasi, Cristoforetti 2026)

## TL;DR
- A multi-scale ConvGRU encoder-forecaster on the Italian Civil Protection (DPC) national composite (1 km, 5 min); main loss **almost-fair CRPS (afCRPS)**, importance sampling of rain events; GAN and RAPSD-penalised variants.
- All IRENE configurations have lower CRPS than STEPS and pretrained DGMR at all lead times; rank histograms are flatter. The ensemble-mean MAE advantage holds for the first 90 min.
- Reports an excess in the highest rank for STEPS that grows with lead time (under-dispersion).

## What it means for cynowcast
- The most recent DL-vs-STEPS-vs-DGMR comparison closest to a Mediterranean climate. Message: (1) the STEPS ensemble is also unreliable without calibration → **EXP-ML3 calibration is required**; (2) UK-DGMR is reasonable enough in Italy to serve as a zero-shot reference.
- afCRPS loss: the loss to use instead of MSE if we train a small ensemble UNet (EXP-ML4).
- The page does not mention a code/weights release.

## Details
- arXiv v1 2026-09-15; numerical CRPS values are not on the abstract page.
- The GAN variant fixes the loss of small-scale variance but produces too much fine-scale power at long lead times.

## Open questions
- Will the weights be released? Would an Italy-trained model transfer to Cyprus better than DGMR?
