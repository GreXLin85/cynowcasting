---
title: "Scale Dependence of the Predictability of Precipitation from Continental Radar Images. Part II: Probability Forecasts"
link: "https://doi.org/10.1175/1520-0450(2004)043<0074:SDOTPO>2.0.CO;2"
year: 2004
kind: paper
tags: [probabilistic-nowcast, lagrangian-persistence, neighbourhood, scale-dependence, maple]
relevance: 3
status: skimmed
---

# Germann & Zawadzki 2004 — Probability forecasts from Lagrangian persistence

## TL;DR
- The persistence of radar patterns is turned into probabilistic forecasts with four techniques; one is a new method that uses the scale–predictability relation (the neighbourhood/scale parameter grows with lead time).
- Over 143 hours of rain, there is roughly a **2×** difference in forecast time between Lagrangian and Eulerian techniques.
- **The slope between optimal scale and lead time is ~1 km/min (Lagrangian) and ~2 km/min (Eulerian).**

## What it means for cynowcast
- A design rule we will use directly: the probability for the Girne (Kyrenia) point can be derived from a neighbourhood whose radius grows with lead time (rough start: r ≈ 1 km × lead_min; 30 min → ~30 km scale, 60 min → ~60 km). This is a cheap probability product without an ensemble (deterministic LP + neighbourhood) and fits our CPU budget.
- Proposed experiment (EXP-TBD: neighbourhood-probability): fixed radius vs. lead-time-dependent radius vs. STEPS ensemble probability; with Brier score / reliability.
- The scale parameter needs care at the sea–land boundary (Girne is on the coast): the neighbourhood will cover mostly sea.

## Details
- Data: North American continental composite, 143 h of summer rain (same as Part I).
- Three of the four techniques include a scale parameter; the skill scores are proposed as a "simple persistence standard" for comparing other methods (NWP, expert systems).
- Source: OpenAlex/AMS abstract text (full text not read).

## Open questions
- The 1 km/min slope is for flat terrain and large systems; in Cyprus (convective cells + orography) we expect a steeper slope — fit it on our own archive.
- For the point probability, is the "scale" a disk radius or a Gaussian smoothing σ? Match it to the paper's definition.
