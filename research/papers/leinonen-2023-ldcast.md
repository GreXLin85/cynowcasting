---
title: "Latent diffusion models for generative precipitation nowcasting with accurate uncertainty quantification"
link: "https://arxiv.org/abs/2304.12891"
year: 2023
kind: paper
tags: [deep-learning, diffusion, latent-diffusion, ensemble, calibration, meteoswiss]
relevance: 2
status: read
---

# LDCast (Leinonen, Hamann, Nerini, Germann, Franch 2023)

## TL;DR
- Latent diffusion (VAE + forecaster + denoiser): 4 frames (20 min) → 20 frames (100 min), 1 km, 5 min; Switzerland, MeteoSwiss, April–September 2018–2021.
- On CRPS it beats DGMR and PySTEPS at all scales on the Swiss test set. Its rank histograms are the flattest (DGMR is U-shaped = overconfident). On FSS it is similar to DGMR.
- On the Germany test (outside the training domain) most of the advantage disappears (behind DGMR on FSS at 10 mm/h), but the calibration advantage remains.

## What it means for cynowcast
- The weights are public, but **CC BY-NC-SA 4.0**, and `ldcast-models.zip` is **4.94 GB** (see `libraries/ldcast.md`).
- CPU: the authors say one member takes ~19 s on a V100 (50 PLMS steps) and could take "≥10 min" on CPU → a 20-member ensemble **does not fit** in the 9.3 min cycle. Not suitable for real-time use; at most an offline comparison.
- A key finding for us: independent evidence that **UK-trained DGMR can be used in Switzerland/Germany without retraining** (better than PySTEPS on FSS).

## Details
- Training: 8x V100; ~53 hours (128x128) + ~5 hours fine-tuning (256x256). The authors' DGMR re-implementation would have needed ~1,100 hours (~46 days) on the same hardware → not finished; the official DGMR was used.
- Evaluation: 1,024 test samples × 32 members; probability matching bias correction from the Swiss validation set.
- When PySTEPS failed, zero rain was assigned; output was capped at ~118 mm/h.
- Code: https://github.com/MeteoSwiss/ldcast (Apache-2.0); weights on Zenodo 7780914.

## Open questions
- Can we cut the number of diffusion steps (e.g. 10 PLMS) and bring one 256x256 member down to ~1–2 min on CPU? How much quality is lost?
