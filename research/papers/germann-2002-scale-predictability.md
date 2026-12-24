---
title: "Scale-Dependence of the Predictability of Precipitation from Continental Radar Images. Part I: Description of the Methodology"
link: "https://doi.org/10.1175/1520-0493(2002)130<2859:SDOTPO>2.0.CO;2"
year: 2002
kind: paper
tags: [lagrangian-persistence, predictability, vet, semi-lagrangian, scale-dependence, maple]
relevance: 3
status: skimmed
---

# Germann & Zawadzki 2002 — Lagrangian persistence and scale-dependent predictability

## TL;DR
- The "lifetime" of radar patterns in Eulerian and Lagrangian space (the decay of forecast–observation correlation) is defined as a measure of predictability; 3 steps: motion field with VET → modified semi-Lagrangian advection (stationary motion assumption) → comparison with observations.
- The same analysis is repeated on images decomposed into scales: large scales live much longer (scale-dependence). This is the basis of MAPLE and of semi-Lagrangian extrapolation in pysteps.
- Limit: a North American continental composite (flat terrain, summer convection); the absolute numbers cannot be transferred directly to a small island with orography like Cyprus.

## What it means for cynowcast
- Baseline definition: "Lagrangian persistence (LP)" is our mandatory reference model; Eulerian persistence is the lower bound. Report both references in all experiments (EXP-TBD: baseline comparison).
- pysteps `extrapolation.semilagrangian` implements the scheme from this paper directly — we don't need to write it ourselves.
- Main takeaway for the point forecast: small-scale structures (< ~10–20 km) become unpredictable within minutes; for the Girne (Kyrenia) point the output must be smoothed over a neighbourhood scale (see germann-2004-probability-forecasts).

## Details
- Method: VET (Laroche & Zawadzki 1995) motion; backward semi-Lagrangian advection; lifetime = the integral of the correlation function over forecast time, or the time when it drops to 1/e.
- In a conference abstract by the same group (Germann & Zawadzki, AMS Radar Conf., https://ams.confex.com/ams/pdfpapers/64495.pdf), for one example event (30 July 1998, 2720 km domain), the time for the correlation to drop to 1/e was: Eulerian ~4 h, Lagrangian ~7 h, 64 km low-pass filtered Lagrangian ~8 h. These numbers are for the continental scale and a very large rain area (~6×10^5 km²).
- Series: Part II (probability forecasts, 2004), Part III (MAPLE operational, Turner 2004), Part IV (limits, Germann 2006).

## Open questions
- The numerical lifetime–scale relation in the full text was not read (AMS paywall). With the ~10 min scan interval in Cyprus, test how stable VET is from two consecutive volumes 9.3 min apart.
- In Cyprus the typical rain area is small and the domain (~250 km radius, mostly sea) is limited: lifetimes will be clearly shorter than at the continental scale; measure the Lagrangian auto-correlation with our own data.
