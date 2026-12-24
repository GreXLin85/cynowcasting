---
title: "Pysteps: an open-source Python library for probabilistic precipitation nowcasting (v1.0)"
link: "https://doi.org/10.5194/gmd-12-4185-2019"
year: 2019
kind: paper
tags: [pysteps, steps, s-prog, optical-flow, ensemble, verification, open-source]
relevance: 3
status: read
---

# Pulkkinen et al. 2019 — pysteps

## TL;DR
- A modular open-source nowcasting library: optical flow (Lucas–Kanade, VET, DARTS), backward semi-Lagrangian advection, FFT cascade, AR(p), noise generators (parametric, nonparametric, SSFT), STEPS/S-PROG, verification tools.
- **The difference between optical flow methods is <2%**; the real gain comes from scale filtering: compared with plain extrapolation, S-PROG gives ~20% higher CSI and ~40% lower MAE at 2 h on Swiss events (US: ~20% MAE).
- Reliable and potentially useful skill: ~3 h at the 0.1 mm/h threshold, **~45 min at the 5 mm/h threshold** (Switzerland).

## What it means for cynowcast
- The skeleton of the main engine. Suggested start: LK or DARTS (fast) + S-PROG (deterministic) + STEPS (ensemble), with AR(2) parameters re-estimated at every nowcast.
- The authors' advice: start from the default configuration; pick a fast optical flow so budget is left for ensemble size; keep updating the AR parameters.
- CPU budget: 710×640 grid, 48 members, 1 h nowcast < 2 min (12 cores). With our 6 cores + a small domain centred on Girne (Kyrenia) (e.g. 256×256 @1 km), 24 members should easily take < 1 min.

## Details
- Transformation: rain is converted to dBR (log); values <0.1 mm/h are set to −15 dBR. Cascade: Gaussian bandpass, 8 levels in the example. AR(2) via Yule–Walker.
- Lifetime: the moment autocorrelation drops to 1/e, or the integral. AR(2) is accurate up to ~3 h.
- DARTS uses 9 images, LK/VET use 2. The DARTS default gives only large-scale advection (slightly worse).
- Ensemble: for 0.1 mm/h, ROC area with n=6 is <0.85 after 2 h, ~0.9 with n=48; little gain from 24→48. For 5 mm/h, a meaningful gain is expected from 48→96+. Slight underdispersion (10–15% of observations fall outside the 24-member ensemble; mostly new convection is missed).
- The ensemble mean loses power at small scales: it departs from the observed spectrum at ~16 km wavelength at 5 min and ~128 km at 60 min.
- Z–R examples: FMI Z=223R^1.53, MeteoSwiss Z=316R^1.5.
- Current stable API (2026): `steps.forecast(dataset, timesteps, n_ens_members=24, n_cascade_levels=6, ar_order=2, noise_method='nonparametric', mask_method='incremental', probmatching_method='cdf', vel_pert_method='bps', num_workers=1, ...)` — the input is now an xarray `dataset`.

## Open questions
- Motion and AR estimation with a 9.3 min time step (pysteps examples use 5 min). Temporal interpolation for the in-between minutes (interpolating the nowcast output to 1 min) should be designed as a separate component.
- Localization (SSFT/Nerini 2017) is said to help in orographic domains, but its compute cost is high — second phase.
