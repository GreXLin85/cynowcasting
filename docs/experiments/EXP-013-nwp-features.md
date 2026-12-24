# EXP-013: Do weather prediction models (NWP) add information to the blend?

> **Answer:** No. Model rain made the forecast worse; CAPE and freezing level stayed at noise level. Not put into operation.
> Decision: no ADR (not put into operation) · Code: `experiments/exp013_nwp_features.py`

## What we tried

We added the rain, CAPE and freezing-level forecasts of the ICON-EU, ECMWF IFS and GFS models as features.
The target was the STEPS+RainNet logistic blend ([EXP-010](EXP-010-rainnet-blend.md)).
The data came from Open-Meteo (2026-12-09…12). We evaluated with 3-day leave-one-day-out cross-validation.

## Result

BSS = Brier skill score; higher is better ([Brier score](../glossary.md)). FAR is at the "başlıyor" ("starting", P ≥ 0.5) threshold.

| Model | BSS 9 min | BSS 56 min | "Başlıyor" FAR |
|---|---|---|---|
| blend (EXP-010) | 0.540 | 0.164 | 0.234 |
| + model rain | 0.502 | 0.104 | 0.312 |
| + CAPE | 0.540 | 0.166 | 0.226 |
| + freezing level | 0.537 | 0.160 | 0.239 |

## Limitations

- Only 3 days. Regime-level features (NWP, CAPE) need at least ~20–30 rainy days.
- The test is optimistic. It used the newest run for each hour; in reality the publication delay is 2–5 hours. The results are an **upper bound**.
- CAPE's positive direction (+0.001–0.002 BSS) is at noise level. With 3 days it cannot be called significant.

<details>
<summary>Method and full results</summary>

### Files

- Script: `experiments/exp013_nwp_features.py`
- Result: `experiments/results/exp013.json`
- NWP cache: `experiments/results/exp013_nwp.npz`

### Question

Do the rain, CAPE and freezing-level forecasts of the ICON-EU, ECMWF IFS and GFS models add information to the STEPS+RainNet logistic blend ([EXP-010](EXP-010-rainnet-blend.md))?

### Setup

- **Data:** Open-Meteo Historical Forecast API, 2026-12-09…12.
  - Hourly, 0.25° grid, 21×25 nodes, covering the radar area.
  - Rain, CAPE and freezing level from the three models were downloaded. ~1 min in total, free.
- **Features** (valid hour = t0 + lead time):

  | Feature | Definition |
  |---|---|
  | `nwp_wet` | Fraction of models giving rain ≥ 0.1 mm/h within ±1 node (~±25 km) of the point |
  | `nwp_logp` | log(mean rain of the models + 0.01) |
  | `cape` | log1p(mean CAPE) |
  | `fzl` | Freezing level, km |

- **Evaluation:** EXP-010's 171 668 points, leave-one-day-out cross-validation (3 days).
- **Constraint (optimistic test):** Historical Forecast stitches together the newest run for each hour. In reality, that run may not yet be published at product time. The publication delay is 2–5 hours. So the results are an **upper bound** on the NWP contribution.

### Full results

| Model | BSS 9 / 19 / 28 / 37 / 47 / 56 min | "Başlıyor" P≥0.5 POD / FAR / CSI | "Olabilir" ("possible") P≥0.2 POD / FAR / CSI |
|---|---|---|---|
| blend (EXP-010) | 0.540 / 0.429 / 0.341 / 0.275 / 0.213 / 0.164 | 0.197 / 0.234 / 0.186 | 0.375 / 0.420 / 0.295 |
| + model rain | 0.502 / 0.377 / 0.279 / 0.210 / 0.150 / 0.104 | 0.169 / 0.312 / 0.157 | 0.377 / 0.524 / 0.266 |
| + CAPE | 0.540 / 0.430 / 0.342 / 0.276 / 0.215 / 0.166 | 0.197 / 0.226 / 0.186 | 0.373 / 0.419 / 0.294 |
| + freezing level | 0.537 / 0.427 / 0.339 / 0.272 / 0.209 / 0.160 | 0.194 / 0.239 / 0.183 | 0.373 / 0.418 / 0.294 |
| + all | 0.503 / 0.377 / 0.279 / 0.211 / 0.151 / 0.105 | 0.169 / 0.309 / 0.157 | 0.376 / 0.523 / 0.266 |

- **Model rain is harmful.**
  - BSS −0.04 at 9 min, −0.06 at 56 min. False alarms 0.23 → 0.31.
  - Where the model says "rain", observed wetness is 0.044; where it says "no rain", 0.013. There is a signal, but it is weak (correlation 0.06).
  - The real problem is generalization. NWP features are **regime-level** information that changes little within a day.
  - With only 3 days, the model learns this feature like a "day ID". It cannot carry it over to the held-out day.
- **CAPE:** +0.001–0.002 BSS and FAR 0.234 → 0.226. The direction is positive but at noise level; with 3 days it cannot be called significant.
- **Freezing level:** slightly negative.

### Decision and next steps

- **Not** put into operation.
- Regime-level features (NWP, CAPE) need at least ~20–30 rainy days.
- As the archive grows, regenerate the EXP-010 samples and retry with the same script.
- Try CAPE first; it is expected to be stronger in summer convection.
- Real-time use must account for run delay (Previous Runs API or our own NWP archive).

</details>
