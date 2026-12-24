---
title: "The effect of flow and orography on the spatial distribution of the very short-term predictability of rainfall from composite radar images"
link: "https://doi.org/10.5194/hess-18-4671-2014"
year: 2014
kind: paper
tags: [orography, predictability, lifetime, cascade, flow-regime, upwind-downwind]
relevance: 3
status: read
---

# Foresti & Seed 2014 — Effect of flow and orography on predictability

## TL;DR
- Eastern Victoria (Australia) radar composite (500×500 km, 2 km, 10 min, Feb 2011–Oct 2012): 8-level FFT cascade; lifetime = integral of the Lagrangian auto-correlation; flow regimes via k-means (6 clusters).
- Lifetime follows a power law with scale (dynamic scaling): weighted means **38–18–8 km: 49.8 min; 18–8–4 km: 19.0 min; 8–4–2 km: 8.3 min; 4–2 km: 5.1 min**; 81–38–18 km: 2.7 h.
- **Lifetime on the upwind slope of the mountains is ~2 times longer than on the downwind (lee) slope**; e.g. in SW flow, 20–40 min before the mountains → 50–70 min on the upwind slope → 20–30 min within/behind the mountains.

## What it means for cynowcast
- Girne (Kyrenia) lies north of the Beşparmak (Kyrenia) range: **in north/northwest flow Girne is upwind (orographic forcing, longer lifetime expected); in southerly flow Girne is on the lee side (short lifetime, decay/rain shadow).** We should design a skill analysis stratified by flow direction and a possible "flow-conditioned" growth/decay correction (EXP-TBD).
- At 10 min time resolution (9.3 min for us), scales <~8 km live shorter than the scan interval → these scales cannot be measured, and S-PROG will remove them at once. Our practical effective resolution is structures of ~10–20 km.
- Lifetime is shortest in convective (northerly flow) regimes and longest in southeasterly flow — the regime–lifetime relation for Cyprus must be derived from our own data.

## Details
- Table 2 (by flow cluster): for 38–18–8 km, 34.4 min (NW) – 79.6 min (SE). Power-law extrapolation: 40–80 s predictability at ~1 km scale (a pessimistic estimate).
- Consistent with Germann et al. (2006): 0.1–0.2 h at 4–8 km. Long-lifetime regions coincide with regions of high climatological rainfall (Berenguer & Sempere-Torres 2013).
- Lee-side rain enhancement is also possible (lee convergence, mountain waves, cold-air pools) — the rule is not absolute.
- The authors leave open whether X-band time resolution is enough to measure small-scale auto-correlation.

## Open questions
- Beşparmak is narrow (~5–10 km wide) and low (~1000 m) — compared with Victoria/Alpine scales the effect may be more local; a separate lifetime map should be made for the Girne area (~20 km).
