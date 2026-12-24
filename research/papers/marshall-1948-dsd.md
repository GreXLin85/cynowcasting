---
title: "The distribution of raindrops with size"
link: "https://doi.org/10.1175/1520-0469(1948)005<0165:TDORWS>2.0.CO;2"
year: 1948
kind: paper
tags: [z-r, dsd, marshall-palmer, qpe]
relevance: 3
status: skimmed
---

# Marshall & Palmer 1948 — exponential DSD and "Z = 200 R^1.6"

## TL;DR
- J. Meteor. 5, 165–166. Exponential form of the raindrop size distribution N(D) = N0·exp(−ΛD), with N0 ≈ 0.08 cm⁻⁴ constant and Λ depending on rain rate.
- The operational "Marshall-Palmer" Z-R relation **Z = 200·R^1.6** (wradlib `zr.z_to_r` default `a=200.0, b=1.6`) comes from this line of work. Gabella & Morin (AMS conference paper) give the power law derived from the exponential fit in MP 1948 Eq. (1)–(3) as **Z = 296·R^1.47** and use the rounded **(Z/300) = R^1.5**.
- Limitation: for stratiform mid-latitude rain; systematic error for convective/orographic/drizzle DSDs.

## What it means for cynowcast
- **Baseline Z-R:** a=200, b=1.6 (EXP baseline). Comparison: a=300, b=1.5 (Eastern Mediterranean literature, see `morin-2007-mediterranean-qpe.md`, `gabella-2013-se-mediterranean-trmm.md`), and R(KDP)/R(A) (X-band).
- The calibration offset (~−19 dB reported for Cyprus) dominates the Z-R choice by far: 19 dB → ~15x error in R (b=1.6). Calibration first, then Z-R.

## Details
```python
R = wrl.zr.z_to_r(wrl.trafo.idecibel(dbz), a=200.0, b=1.6)   # mm/h
# pysteps metadata: zr_a=200., zr_b=1.6
```
- A 1 dB error in Z → 10^(1/16) ≈ 15.5% error in R (b=1.6).

## Open questions
- Is there Cyprus disdrometer data (Loulli 2025 "future work: disdrometer")? For a local a, b fit.
