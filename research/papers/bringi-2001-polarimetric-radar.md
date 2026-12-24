---
title: "Polarimetric Doppler Weather Radar: Principles and Applications (book)"
link: "https://doi.org/10.1017/CBO9780511541094"
year: 2001
kind: paper
tags: [dual-pol, kdp, r-kdp, theory, textbook]
relevance: 1
status: to-read
---

# Bringi & Chandrasekar 2001 — Polarimetric Doppler Weather Radar

## TL;DR
- A Cambridge University Press book (published 2001-08-30): scattering, polarisation, propagation, pulsed Doppler-polarimetric radar engineering, signal theory, spectral estimation and meteorological applications.
- The basic reference for R(KDP), R(KDP, ZDR) and attenuation–ΦDP relations; C- and X-band R(KDP) relations are derived from this and related literature.
- We did not read the book's content in this work; the coefficients below are given as verified from the Py-ART code.

## What it means for cynowcast
- KDP is independent of attenuation and calibration → use R(KDP) in heavy rain (KDP ≳ 0.3–0.5 deg/km) and R(Z) in light rain. The Cyprus KDP is computed by UV8 (±15 deg/km, ~0.12 deg/km step) and GAMIC; producing our own KDP from PHIDP (`wrl.dp.phidp_kdp_vulpiani`) may give more control.

## Details
- Verified band defaults (Py-ART `qpe._coeff_rkdp_table`, R = α·KDP^β, KDP in deg/km):
  - S: 50.70, 0.85 (Beard & Chuang); **C: 29.70, 0.85** (Beard & Chuang); **X: 15.81, 0.7992** (Brandes).
- Usage: `R = 15.81 * np.sign(kdp) * np.abs(kdp)**0.7992` (mask negative KDP noise).

## Open questions
- The book's C/X R(KDP) coefficients and its temperature/DSD sensitivity tables have not been read (status: to-read).
