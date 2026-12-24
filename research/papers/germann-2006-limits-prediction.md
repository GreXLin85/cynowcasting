---
title: "Predictability of Precipitation from Continental Radar Images. Part IV: Limits to Prediction"
link: "https://doi.org/10.1175/JAS3735.1"
year: 2006
kind: paper
tags: [predictability, growth-decay, motion-uncertainty, lagrangian-persistence]
relevance: 2
status: skimmed
---

# Germann, Zawadzki & Turner 2006 — Limits to prediction

## TL;DR
- Over 1424 hours of North American rain, the Lagrangian persistence error is split into two components: (i) growth/decay of the rain, (ii) change of the motion field over time.
- The role of motion field change is "small but not negligible"; the dominant error source is growth/decay.
- Lifetime varies with location; regions of high predictability and regions of non-stationary storm motion can be mapped.

## What it means for cynowcast
- Prioritisation: tackling growth/decay (orography, sea–land, diurnal cycle) gains more than polishing the optical flow algorithm. Consistent with the "optical flow difference <2%" finding in the pysteps paper.
- Location-dependent lifetime idea → deriving a Girne (Kyrenia)-specific "climatological lifetime" map/statistic (in the style of Foresti & Seed 2014) is a sensible analysis step.

## Details
- Lifetime at the 4–8 km scale is 0.1–0.2 h (as cited in Foresti & Seed 2014; wavelet decomposition, US composite).
- Source: Crossref abstract text + the citation in Foresti & Seed 2014.

## Open questions
- In Cyprus the share of motion change may be larger (flow deflection around the mountains, coastal convergence) — measure it by comparing VET/LK motion between two consecutive scans.
