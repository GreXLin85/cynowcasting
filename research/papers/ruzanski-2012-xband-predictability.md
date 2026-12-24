---
title: "An Investigation of the Short-Term Predictability of Precipitation Using High-Resolution Composite Radar Observations"
link: "https://doi.org/10.1175/JAMC-D-11-069.1"
year: 2012
kind: paper
tags: [predictability, x-band, casa, lifetime, lagrangian-persistence]
relevance: 3
status: skimmed
---

# Ruzanski & Chandrasekar 2012 — short-term predictability in X-band data

## TL;DR
- Eulerian/Lagrangian lifetime is measured at microalpha (0.2–2 km) to mesobeta (20–200 km) scales with CASA X-band composite data (0.5 km, 1 min, 1 dBZ).
- **Lifetime ≈ 14–15 min (Eulerian) and 20–21 min (Lagrangian).**
- A linear relation between predictability and space-time structure is proposed from microalpha to macrobeta (2000–10000 km).

## What it means for cynowcast
- A realistic expectation for an X-band network + small domain + convective rain: the "useful" horizon of deterministic LP is on the order of ~20 min. At a 60 min horizon, a probabilistic/neighbourhood-based product is essential.
- Our 9.3 min scan interval is about half of this lifetime → the latest observation may already be "old"; minimizing the minutes of latency (data arrival + compute) matters.

## Details
- J. Appl. Meteor. Climatol. 51:912–925. Foresti & Seed (2014) find this 20 min value not directly comparable with their own STEPS scale analysis (upscaling here, scale separation there).

## Open questions
- Lifetime may be longer in Cyprus winter rain (Cyprus low frontal bands); it should be measured by event type in our own archive.
