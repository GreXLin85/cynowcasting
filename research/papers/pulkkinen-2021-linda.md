---
title: "Lagrangian Integro-Difference Equation Model for Precipitation Nowcasting (LINDA)"
link: "https://doi.org/10.1175/JTECH-D-21-0013.1"
year: 2021
kind: paper
tags: [linda, growth-decay, cell-identification, convective, ensemble]
relevance: 2
status: skimmed
---

# Pulkkinen, Chandrasekar & Niemi 2021 — LINDA

## TL;DR
- Five components to overcome the limits of LP for convective rain at a 1-hour horizon: (1) rain cell identification, (2) advection, (3) an AR process for cell growth/decay, (4) convolution for the loss of predictability at small scales, (5) stochastic perturbation. LINDA-D (deterministic), LINDA-P (probabilistic).
- 11 events (2018–20, NEXRAD DFW + US mosaic): at the 5 mm/h threshold for a **30 min** nowcast, ETS +48% and POD +34% (vs LP); +15%/+16% vs the second-best method; ROC skill +10%.
- Authors: in intense local rain, classic extrapolation is weak beyond 30 min.

## What it means for cynowcast
- Available in pysteps as `nowcasts.linda` (merged in 2021). The strongest classic candidate for moderate-to-intense convective cells (5–20 mm/h); it should be included in EXP-TBD for winter convective showers in Girne (Kyrenia).
- Compute cost is higher than S-PROG (especially LINDA-P) — the CPU budget should be measured.
- According to a 2025 GMD cell-tracking study (Switzerland), LINDA underestimates mean cell rain intensity the least; S-PROG overestimates cell area/volume because of blurring.

## Details
- J. Atmos. Oceanic Technol. 38(12):2125–2145. Advection is separated from the other components in Lagrangian coordinates.

## Open questions
- Cell identification thresholds and AR estimation with a 9.3 min step; LINDA will also fail for cells that form quickly over the sea (initiation).
