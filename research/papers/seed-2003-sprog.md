---
title: "A Dynamic and Spatial Scaling Approach to Advection Forecasting (S-PROG)"
link: "https://doi.org/10.1175/1520-0450(2003)042<0381:ADASSA>2.0.CO;2"
year: 2003
kind: paper
tags: [s-prog, cascade, ar-model, scale-dependence, deterministic]
relevance: 3
status: skimmed
---

# Seed 2003 — S-PROG

## TL;DR
- Rain fields scale both spatially and dynamically: the lifetime of a feature depends on its scale (large features evolve slowly).
- The log(reflectivity) field is decomposed into a cascade; the Lagrangian time evolution of each level is modelled with an **AR(2)** model → the forecast smooths itself as lead time grows; adding noise turns it into a conditional simulation.
- Limitation: smoothing quickly removes intense cores (see Sydney 2000 FDP: after 10 min, S-PROG has almost no >20 mm/h left).

## What it means for cynowcast
- `nowcasts.sprog.forecast` in pysteps — our main deterministic candidate. In Imhoff 2020, the method with the longest decorrelation time (PS-D) is S-PROG-based.
- Suitable for "rain yes/no + rough intensity" in the Girne (Kyrenia) product; for heavy showers it should be shown together with LP or ensemble quantiles.

## Details
- pysteps stable defaults: `n_cascade_levels=6`, `ar_order=2`, `extrap_method='semilagrangian'`, `decomp_method='fft'`, `bandpass_filter_method='gaussian'`, `probmatching_method='cdf'`, `precip_thr` required, `norain_thr=0.0`.
- Imhoff et al. 2020 configuration: 8 cascade levels, LK (t−3..t), AR(2), S-PROG mask threshold 0.1 mm/h, mean-based probability matching.
- pysteps paper: compared with plain extrapolation, S-PROG gives ~20% higher CSI and ~40% lower MAE after 2 h on Swiss events.

## Open questions
- Is AR(2) parameter estimation stable with a 9.3 min time step (3 images ≈ 19 min of history)? The lifetime of small cascade levels may be shorter than the scan interval (Foresti & Seed: ~5 min at 4–2 km scale) → in practice these levels reset to zero at once; test n_cascade_levels between 6 and 8.
