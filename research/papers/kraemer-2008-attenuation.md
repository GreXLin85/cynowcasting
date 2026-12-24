---
title: "Improved C-band radar data processing for real time control of urban drainage systems (constrained gate-by-gate attenuation correction)"
link: "https://github.com/wradlib/wradlib/blob/main/docs/refs.bib"
year: 2008
kind: paper
tags: [attenuation, constrained, c-band, wradlib]
relevance: 2
status: to-read
---

# Kraemer & Verworn 2008 — Constrained iterative attenuation correction

## TL;DR
- Kraemer, S. & Verworn, H. R., 11th International Conference on Urban Drainage, Edinburgh, 2008 (wradlib `refs.bib` entry `Kraemer2008`; the year "2009" in the brief is 2008 in the wradlib source). Full text not found.
- Idea: stabilise the Hitschfeld-Bordan forward correction by **lowering the k = a·Z^b coefficients (a, b) step by step whenever constraints are violated** (e.g. corrected Z ≤ threshold, PIA ≤ threshold).
- wradlib `atten.correct_attenuation_constrained` generalises this approach (Jacobi & Heistermann 2016, Geomatics Nat. Haz. Risk 7:1785–1799, https://doi.org/10.1080/19475705.2016.1155080 — benchmark with 6 years of C-band data in southwest Germany).

## What it means for cynowcast
- If PHIDP turns out too coarse (8-bit, ~1.4 deg), Z-only constrained correction is the fallback method. The default coefficients are for C-band; they must be adapted to X-band.

## Details
- wradlib signature: `correct_attenuation_constrained(gateset, *, a_max=1.67e-4, a_min=2.33e-5, n_a=4, b_max=0.7, b_min=0.65, n_b=6, gate_length=1.0, constraints=None, constraint_args=None, sector_thr=10)`.
- Constraint functions: `constraint_dbz(gateset, pia, thrs_dbz)`, `constraint_pia(gateset, pia, thrs_pia)`. First `a` iterates `a_max→a_min` (n_a steps), then `b` iterates `b_max→b_min` (n_b steps); small sectors that conflict with the constraint are handled by bisection (`sector_thr`).
  ```python
  pia = wrl.atten.correct_attenuation_constrained(
      dbz, a_max=1.67e-4, a_min=2.33e-5, n_a=100, b_max=0.7, b_min=0.65, n_b=6, gate_length=0.1,
      constraints=[wrl.atten.constraint_dbz, wrl.atten.constraint_pia], constraint_args=[[59.0], [20.0]])
  dbz_corr = dbz + pia
  ```
  (Verified: wradlib `docs/notebooks/attenuation/pia.md` — Kraemer: only `constraint_dbz` at 59 dBZ, `n_a=100`; Jacobi 2016 "modified Kraemer": 59 dBZ **and** PIA ≤ 20 dB.)

## Open questions
- The constraint values and C-band results of the original paper have not been read.
- The `a_max/a_min` range for X-band.
