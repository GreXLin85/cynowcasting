# EXP-010: Does an off-the-shelf RainNet improve STEPS's point probability?

> **Answer:** Yes. The STEPS + RainNet logistic blend beats STEPS at every lead time and went into operation. For the "başlıyor" ("starting") alert, false alarms drop from 0.36 to 0.23.
> Decision: [ADR-007](../decisions/ADR-007-rainnet-blend.md) · Code: `experiments/modal_app.py::blend`, `experiments/exp010_blend_fit.py`

## What we tried

In 287 cases, at 600 points per case, we combined the STEPS probability with an off-the-shelf [RainNet](../glossary.md) forecast. We tried four RainNet variants (1/2 km, raw/calibrated scale) and two blend forms (linear, logistic). We ran 3-fold leave-one-day-out cross-validation. As a control, we applied Platt scaling to STEPS alone.

## Result: the blend raises Brier skill at every lead time

BSS = [Brier](../glossary.md) skill against climatology; higher is better:

| Model | 9 min | 28 min | 56 min |
|---|---|---|---|
| STEPS (current) | 0.473 | 0.256 | 0.087 |
| STEPS + Platt (control) | 0.452 | 0.240 | 0.088 |
| RainNet rn2c alone | 0.508 | 0.269 | 0.056 |
| STEPS + rn2c linear | 0.522 | 0.304 | 0.119 |
| **STEPS + rn2c logistic (selected)** | **0.539** | 0.340 | 0.163 |

The information comes from RainNet, not from recalibration: the Platt control does not improve STEPS.

## Limitations

- Only 3 days of winter rain. Coefficient variability between days is small (linear w 0.55–0.7, 9 min).
- The truth is still the radar itself.
- The coefficients must be refitted as the archive grows (commands below).

<details>
<summary>Method and full results</summary>

### Question, files, cost

- Question: Does an off-the-shelf RainNet (DWD) forecast add information to STEPS's point probability? If so, in what form and at which lead times?
- Scripts:
  - `experiments/build_frames.py`: the whole archive, operational "priority" composite
  - `experiments/modal_app.py::blend`: Modal A10G, sampling
  - `experiments/exp010_blend_fit.py`: fitting and cross-validation
- Raw results:
  - `experiments/results/exp010_samples.npz`: 172 200 points × 6 lead times
  - `experiments/results/exp010.json`
- Decision: [ADR-007](../decisions/ADR-007-rainnet-blend.md)
- Cost: Modal ~$0.89 (12 parallel A10G containers; including container start-up and image loading). Per case, STEPS takes 2.5 s and the 4 RainNet variants take 0.4 s in total (GPU).

### Setup

- **Data:** 287 cases (12-10 … 12-12, three days; all eligible t0s with wet fraction ≥ 0.003), operational composite.
- **Points:** In each case, 600 random points observed at t0 and < 60 km from the nearest rain. Wet points are included.
  - Target: 3×3 km mean ≥ 0.1 mm/h; base rate ~0.036.
  - The onset evaluation uses dry points only (dist > 2 km): 159 570 points, 11 822 observed onsets.
- **Features:** All in the same neighbourhood disc as in operation, r = 2 km + 0.1 km/min:
  - STEPS-20 (2 km) probability P_steps
  - wet fraction (≥ 0.1) and mean of the RainNet field inside the disc
- **RainNet variants** (6 recursive steps):
  - `rn1`: 1 km, raw rain
  - `rn1c`: 1 km, raw × 10^(12.5/16), i.e. calibrated scale
  - `rn2`: 2 km, raw rain
  - `rn2c`: 2 km, calibrated scale

  At 2 km, the pixel shift over our 9.3 min step is close to DWD's 1 km / 5 min training.
- **Blend forms:**
  - linear: w·frac + (1−w)·P_steps; w chosen by Brier on the training days
  - logistic: σ(b0 + b1·logit P_steps + b2·frac + b3·log(mean + 0.01))

  Both were fitted separately for each lead time.
- **Verification:** leave-one-day-out cross-validation (3 folds). As a control, Platt scaling on STEPS alone.

### Results (cross-validation)

BSS (Brier skill against climatology):

| Model | BSS 9 / 19 / 28 / 37 / 47 / 56 min |
|---|---|
| STEPS (current) | 0.473 / 0.350 / 0.256 / 0.187 / 0.131 / 0.087 |
| extrap neighbourhood | 0.398 / 0.254 / 0.152 / 0.069 / 0.002 / −0.046 |
| STEPS + Platt (control) | 0.452 / 0.337 / 0.240 / 0.171 / 0.123 / 0.088 |
| RainNet rn2c alone | 0.508 / 0.382 / 0.269 / 0.187 / 0.114 / 0.056 |
| STEPS + rn2c linear | 0.522 / 0.403 / 0.304 / 0.233 / 0.169 / 0.119 |
| STEPS + rn1 logistic | 0.522 / 0.413 / 0.323 / 0.254 / 0.183 / 0.136 |
| STEPS + rn2 logistic | 0.508 / 0.394 / 0.291 / 0.220 / 0.151 / 0.103 |
| STEPS + rn1c logistic | 0.538 / 0.429 / **0.344** / 0.274 / **0.213** / **0.165** |
| **STEPS + rn2c logistic (selected)** | **0.539** / **0.429** / 0.340 / **0.275** / 0.212 / 0.163 |

Onset detection at dry points (within 60 min):

| Model | P ≥ 0.5: POD / FAR / CSI | P ≥ 0.2: POD / FAR / CSI | POD for onsets in the first 20 min (P ≥ 0.5) |
|---|---|---|---|
| STEPS | 0.147 / 0.361 / 0.136 | 0.408 / 0.564 / 0.267 | 0.260 |
| extrap | 0.314 / 0.498 / 0.240 | 0.523 / 0.600 / 0.293 | 0.460 |
| **STEPS + rn2c logistic** | **0.198 / 0.234 / 0.186** | 0.375 / **0.420** / **0.295** | 0.333 |

Reliability at the first lead time (9 min), bin → observed frequency:

| Forecast | 0.15 | 0.35 | 0.55 | 0.75 | 0.95 |
|---|---|---|---|---|---|
| STEPS | 0.172 | 0.298 | 0.485 | 0.733 | 0.911 |
| Blend | 0.162 | 0.316 | 0.529 | 0.756 | 0.951 |

### Findings

- **The blend beats STEPS at every lead time.** BSS is +14% at 9 min and +87% at 56 min. The information comes from RainNet, not from recalibration: the Platt control does not improve STEPS.
- **"Başlıyor" (P ≥ 0.5) alert:**
  - false alarms drop from 0.36 to 0.23
  - detected onsets rise from 0.15 to 0.20
  - CSI +37%
- **"Olabilir" ("possible", P ≥ 0.2) tier:** false alarms drop from 0.56 to 0.42, and CSI rises.
- **Logistic beats linear blending.** The logistic form can use RainNet's rain intensity (log mean); most of the coefficient weight is on this feature.
- **Calibrated-scale input (`c`) is better.** RainNet was trained on heavier rain at DWD, and the scaled input is closer to its distribution.
- **2 km and 1 km are the same:** BSS ±0.004. We chose 2 km because it is 4 times cheaper on CPU.
- **Side finding (bug):** In operation, STEPS was running on calibrated (offset) rain. In the same case, this inflated the point probability by ~50% (mean P 0.45 vs 0.29).
  - All verification (EXP-005…010) was done with raw rain.
  - Fix: STEPS runs on raw rain; the MFB offset is applied only to intensity (members are scaled, and the P threshold by the same ratio).
  - See [ADR-005](../decisions/ADR-005-calibration.md).

### Refitting

Refit as the archive grows:

```bash
modal run ../experiments/modal_app.py::blend
uv run python ../experiments/exp010_blend_fit.py
```

Then copy the coefficients into `engine/src/cynowcast/nowcast/blend_coef.json`.

</details>
