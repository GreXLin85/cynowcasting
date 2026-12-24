---
title: "Advection-Free Convolutional Neural Network for Convective Rainfall Nowcasting"
link: "https://doi.org/10.1109/JSTARS.2023.3238016"
year: 2023
kind: paper
tags: [deep-learning, lagrangian, advection, pysteps, hybrid, fmi, linda]
relevance: 2
status: skimmed
---

# L-CNN (Ritvanen, Harnist, Aldana, Mäkinen, Pulkkinen 2023, IEEE JSTARS)

## TL;DR
- Instead of teaching motion to the CNN: first move the fields into **Lagrangian coordinates** with optical flow. The CNN (a RainNet-type U-Net) learns only the **differences (growth/decay)** between consecutive Lagrangian fields. Then move back with advection.
- FMI (Finland) radar composite, focused on convective rain; reported to represent the temporal evolution of rain better than the RainNet and LINDA (pysteps) references.
- Follow-up: LUPIN (Pavlík et al. 2024, arXiv 2402.10747) — end-to-end with a fully differentiable semi-Lagrangian operator.

## What it means for cynowcast
- **The hybrid idea that "fits us" best**: we are building pysteps extrapolation anyway. Restricting ML to the residual growth/decay instead of motion makes learning easier with little data (the model does not have to learn translation invariance). A template for a small residual UNet trained on little data (an EXP-ML4 variant).
- The code is public: https://github.com/fmidev/lagrangian-convolutional-neural-network (MIT); a version with Swiss data is on Zenodo 11242483; RainNet PyTorch port https://github.com/fmidev/rainnet (MIT).
- Whether the pretrained FMI checkpoints can be downloaded publicly was **not verified** in this review (the paper says the checkpoints and nowcasts are archived).

## Details
- Pipeline: (1) convert the FMI composite to Lagrangian coordinates (pysteps motion), (2) train L-CNN, (3) produce nowcasts, (4) verify against RainNet/LINDA/extrapolation references.
- Numerical ETS/CSI values by lead time could not be extracted in this review (the full paper could not be accessed).

## Open questions
- With how many events/months of data does L-CNN beat extrapolation? Is one winter season in Cyprus enough?
- Would the FMI checkpoint (Finnish radar, 5 min) work zero-shot as a residual model on our data?
