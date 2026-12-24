---
title: "Skilful precipitation nowcasting using deep generative models of radar"
link: "https://doi.org/10.1038/s41586-021-03854-z (arXiv: https://arxiv.org/abs/2104.00954)"
year: 2021
kind: paper
tags: [deep-learning, gan, generative, ensemble, dgmr, pretrained, uk]
relevance: 3
status: read
---

# DGMR (Ravuri et al. 2021, Nature)

## TL;DR
- Conditional GAN (generator + spatial/temporal discriminator): 4 radar frames (20 min) in → 18 frames (5–90 min) out, 1 km, 5 min; it produces an ensemble through the latent z.
- 56 Met Office experts ranked DGMR ahead of PySTEPS, UNet and Axial Attention in 88% of cases (89% at 10 mm/h). CSI is significantly better than PySTEPS at all thresholds (p<1e-4); CRPS is similar to PySTEPS at large scales.
- Limitations: the ensemble is under-dispersive compared with PySTEPS (rank histogram), intense rain rates fade by T+90, and isolated showers are hard.

## What it means for cynowcast
- **The pretrained UK model is public** (TF-Hub snapshot, CC BY 4.0; see `libraries/dgmr-tfhub.md`). It can be applied zero-shot to a 256x256 1 km input → **EXP-ML1 (proposal): DGMR zero-shot vs pysteps STEPS/LINDA, at the Girne (Kyrenia) point**.
- Our CPU measurement (randomly initialized PyTorch port, `dgmr` package, 6 cores): generator 53.6M parameters, 256x256x18 steps, **one sample ≈19 s, peak RSS ≈0.9 GB**. A 10-member ensemble ≈3 min → fits the 9.3 min radar cycle; 20 members is borderline (~6.5 min).
- Mismatches: (1) the model expects 4 frames at 5 min steps, our radar is ~9.3 min → the input frames need time interpolation to 5 min with optical flow (an error source); (2) the training climate is the UK (mostly frontal/stratiform), while Cyprus has winter convective + orographic (Beşparmak (Kyrenia) range) rain → domain shift; (3) the input is mm/h, quantized to 1/32 mm/h, clipped at 128 mm/h.

## Details
- Data: UK RadarNet4 1536x1280 km composite; training 2016–2018 (~1.5M samples, 256x256 random crops, rainy crops importance-sampled), test 2019 (66,851 samples).
- Training: 16 TPU cores, ~1 week, 5e5 generator steps (2 discriminator steps per step), batch 16, lr G=5e-5 / D=2e-4, grid-cell regularizer λ=20.
- Inference: median 1.3 s/sample on a V100, 25.7 s/sample on a 10-core AMD EPYC CPU (the paper does not give the area size, most likely the full UK area).
- Blurring: at T+90, UNet's effective resolution is 32 km and Axial Attention's is 16 km; DGMR preserves the spectrum.
- When retrained on US MRMS (2017–2019), results were "comparable" (no numbers given).
- External validation: the LDCast paper (Leinonen 2023) used the official UK DGMR on Swiss and German data without retraining: close to LDCast on FSS and better than PySTEPS, but with a U-shaped rank histogram (overconfident). IRENE (2026) used DGMR as a benchmark in Italy.

## Open questions
- Does UK-trained DGMR beat PySTEPS on Eastern Mediterranean convective cells (fast growth/decay)? The domain shift should be measured.
- The effect of 9.3 min → 5 min interpolation on DGMR output; alternative: feed the 4 frames directly (with the wrong time interval) and correct the speed.
- How many ensemble members are needed for the point (Girne) probability; can the under-dispersion be fixed with calibration (EXP-ML3)?
