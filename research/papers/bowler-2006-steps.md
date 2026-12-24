---
title: "STEPS: A probabilistic precipitation forecasting scheme which merges an extrapolation nowcast with downscaled NWP"
link: "https://doi.org/10.1256/qj.04.100"
year: 2006
kind: paper
tags: [steps, ensemble, stochastic-noise, nwp-blending, velocity-perturbation]
relevance: 3
status: skimmed
---

# Bowler, Pierce & Seed 2006 — STEPS

## TL;DR
- An ensemble-based probabilistic precipitation forecast that blends an extrapolation nowcast with downscaled NWP (Short-Term Ensemble Prediction System).
- Motion and evolution uncertainties are quantified separately; **evolution (growth/decay) uncertainty matters more than motion uncertainty.**
- In the March 2003 evaluation it had skill beyond 6 hours (thanks to NWP blending).

## What it means for cynowcast
- pysteps `nowcasts.steps.forecast` implements it; it is our main candidate for producing an ensemble probability (P(rain at Girne)). NWP blending (pysteps `blending`) is secondary for 0–60 min; pure nowcasting comes first.
- The velocity perturbation defaults come from this paper ("BPS06"): in pysteps `vel_pert_method='bps'`, `p_par=[10.88, 0.23, -7.68]`, `p_perp=[5.76, 0.31, -2.72]`. These are for the UK/FMI/MCH; Cyprus may need its own fit (pysteps `scripts/fit_vel_pert_params.py`).
- CPU budget: ensemble size (e.g. 12–24) and domain size (a cropped area centred on Girne (Kyrenia)) are the deciding factors.

## Details
- QJRMS 132(620):2127–2155. Small scales (which NWP cannot resolve) are injected as stochastic noise; it can produce PDFs of area/time averages (e.g. for catchment runoff forecasts).
- pysteps steps.forecast stable defaults: `n_ens_members=24`, `n_cascade_levels=6`, `ar_order=2`, `noise_method='nonparametric'`, `mask_method='incremental'`, `probmatching_method='cdf'`, `vel_pert_method='bps'`, `num_workers=1`.

## Open questions
- Full text not read. In Cyprus (small domain, lots of sea), the spatial statistics of nonparametric noise may be estimated noisily because the radar area is small — test parametric vs nonparametric.
