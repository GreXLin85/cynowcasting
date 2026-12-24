# ADR-007: STEPS + RainNet blend for the point probability

> **Decision:** We compute the point rain probability as a logistic blend of the STEPS probability and the output of the ready-made [RainNet](../glossary.md) model.
>
> **Status:** accepted · Evidence: [EXP-010](../experiments/EXP-010-rainnet-blend.md)

## Why?
- RainNet was the best deterministic model in the first 10 min, but on its own it was weak after 30 min (EXP-007).
- Brier skill: 0.47 → 0.54 at 9 min, 0.09 → 0.16 at 56 min.
- False alarms in the "Başlıyor" ("Starts") warning: 0.36 → 0.23.

## Trade-offs
- +5 s per product; cycle RSS 1.6 → 2.2 GB; venv +~1 GB (torch CPU).
- The coefficients must be refitted as the archive grows.
- Intensity bands and the map still come only from the STEPS members.

<details>
<summary>Details</summary>

**Previous:** [ADR-003](ADR-003-nowcast-method.md) chose STEPS; ML had not been put into operation (EXP-007).

### Context
In EXP-007 the ready-made RainNet was the best deterministic model in the first 10 min, but on its own it was weak after 30 min. A blend can combine the strengths of both models.

### Parameters
- The operational cycle runs RainNet (DWD weights, torch CPU) for every product:
  - at 2 km, input raw rain × 10^(12.5/16)
  - 9 recursive steps
  - the result is interpolated to 5 min leads and stored in `ens.npz` as `rn`
- Point probability: P = σ(b0 + b1·logit P_steps + b2·frac(RN ≥ 0.1) + b3·log(mean RN + 0.01)).
  - The features are computed on the same neighbourhood disc.
  - The coefficients are interpolated by lead minute: `engine/src/cynowcast/nowcast/blend_coef.json`.
- The weights are in `data/models/rainnet_weights.h5` (Zenodo 3630429). If torch is missing or an error occurs, it falls back to the pure STEPS probability; the `meta.blend` field becomes null.
- Intensity bands and the map still come from the STEPS members.

### Results
- Brier skill: 0.47 → 0.54 at 9 min, 0.09 → 0.16 at 56 min.
- False alarms in the "Başlıyor" warning: 0.36 → 0.23.
- Cost: +5 s per product, cycle RSS 1.6 → 2.2 GB, venv +~1 GB (torch CPU).
- The coefficients will be refitted as the archive grows (EXP-010 "Limitations").

</details>
