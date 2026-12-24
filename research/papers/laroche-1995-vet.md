---
title: "Retrievals of Horizontal Winds from Single-Doppler Clear-Air Data by Methods of Cross Correlation and Variational Analysis"
link: "https://doi.org/10.1175/1520-0426(1995)012<0721:ROHWFS>2.0.CO;2"
year: 1995
kind: paper
tags: [vet, optical-flow, motion-estimation, variational]
relevance: 2
status: skimmed
---

# Laroche & Zawadzki 1995 — origin of VET (Variational Echo Tracking)

## TL;DR
- Compares cross-correlation and variational analysis methods for retrieving horizontal winds from single-Doppler clear-air data (a sea-breeze front case). This is the basis of VET.
- VET finds the displacement field that warps the reference image onto the target. It minimizes a cost (squared residual difference + smoothness penalty). A coarse→fine scale (sector) procedure lowers the risk of a local minimum.
- Used as the motion method in MAPLE (Germann & Zawadzki 2002).

## What it means for cynowcast
- Ready in pysteps: `pysteps.motion.vet.vet`. Because it is global/variational, it also gives a smooth field over rain-free areas. In Cyprus, with large sea areas and scattered cells, this may be an advantage over LK.
- Cost: LK and DARTS take <5 s, while VET is slower (pysteps paper). It still fits the real-time budget of our 9.3 min scan interval. It should be included in EXP-TBD (motion comparison: LK vs VET vs DARTS).

## Details
- pysteps defaults (stable docs): `sectors=((32,16,4,2),(32,16,4,2))`, `smooth_gain=1e6`, `first_guess=None` (zero), `padding=0`, optimizer scipy `minimize` CG (Polak–Ribière). Input: a field with a time dimension of 2 (reference + target).
- With a masked array, only unmasked pixels enter the residual term → a beam-blockage/clutter mask can be passed in directly.

## Open questions
- The full paper was not read; the pysteps documentation (https://pysteps.readthedocs.io/en/stable/generated/pysteps.motion.vet.vet.html) was used as the reference.
- With ~9 min intervals and large displacements (e.g. 15 m/s → ~8 km per scan), the `sectors` and `smooth_gain` settings need testing.
