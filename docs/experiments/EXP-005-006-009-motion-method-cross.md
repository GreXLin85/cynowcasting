# EXP-005/006/009: Which motion and nowcast method is best, and how much does resolution matter?

> **Answer:** [STEPS](../glossary.md)-20 with [LK](../glossary.md) motion gives the best probability; operations use it at 2 km. 1 km is 5–10% better only in the first 20 min, but ~30× more expensive.
> Decision: [ADR-003](../decisions/ADR-003-nowcast-method.md), [ADR-002](../decisions/ADR-002-composite-and-qc.md) · Code: `experiments/exp_main.py`, `experiments/modal_app.py::heavy`

## What we tried

We picked 40 cases from a 2.5-day archive. First we compared four motion methods, then six nowcast methods. Finally we scored combinations of resolution, member count and motion on the same cases. The radar itself was used as the truth.

## Result: STEPS-20 gives the best Brier score, 2 km is enough

P(R ≥ 0.1 mm/h) [Brier score](../glossary.md), lower is better:

| Configuration | 9 min | 28 min | 56 min | s/case |
|---|---|---|---|---|
| STEPS-20 LK 1 km | **0.0167** | **0.0234** | **0.0281** | 10.4† |
| **STEPS-20 LK 2 km (operational)** | 0.0185 | 0.0245 | 0.0289 | 2.4 |
| STEPS-10 LK 2 km | 0.0189 | 0.0254 | 0.0302 | 2.5 |
| STEPS-20 VET 2 km | 0.0185 | 0.0249 | 0.0286 | 6.6† |
| extrap LK 2 km (0/1) | 0.0282 | 0.0410 | 0.0510 | 0.3 |

† Modal, 8 cores. In the motion comparison, LK leads in 9 min CSI with 0.458 (VET 0.397) and takes 1.6 s per case.

## Limitations

- 2.5 days, one season, mostly light to moderate showers. The cases are correlated in time.
- The truth is the radar itself. There are no measurements in Girne (Kyrenia) for onset verification with ground observations (AWS).
- The tables were produced with the "lowest" composite; the operational "priority" is better, so skill may be underestimated.

<details>
<summary>Method and full results</summary>

### Questions and files

- Questions:
  - Which optical flow? (005)
  - Which extrapolation/ensemble method? (006)
  - How do resolution, member count and composite act together? (009)
- Scripts:
  - `experiments/exp_main.py` (local; stages `motion methods cross comp`)
  - `experiments/modal_app.py::heavy` (Modal; 1 km STEPS, LINDA, VET-STEPS, case chunks in parallel)
  - `experiments/exp003b_paired.py`
- Raw results: `experiments/results/exp_main.json`, `modal_heavy.json`, `modal_ml.json`, `exp003b_paired.json`
- Decision: [ADR-003](../decisions/ADR-003-nowcast-method.md), [ADR-002](../decisions/ADR-002-composite-and-qc.md)

### Setup

- **Archive:** 384 LCA–PFO composite frames, 2026-12-09 23:53 – 12-12 13:45 UTC (S3 backfill and the collector). "lowest" composite, Z = 200R^1.6, offset 0.
- **Cases:** four past frames and 6 leads (9.3 / 18.7 / 28 / 37 / 47 / 56 min) must have no gaps; at t0, ≥ 0.2% of the area must be wet. 40 cases were picked at equal intervals (12-10: 14, 12-11: 16, 12-12: 10). The "[10 cases]" rows are every fourth of these.
- **Scoring:** only pixels where the truth is observed **and** the advected observation mask is > 0.5.
- **Metrics:**
  - CSI/POD/FAR @ 0.1 / 1 / 5 mm/h
  - FSS (1 mm/h; 1/5/11/21 km)
  - wet MAE
  - CRPS and P(≥ 0.1) Brier (ensemble)
  - pixel-level onset: for pixels dry at t0, the share where the first observed wet step matches the forecast within ±1 step ("hit"), the absolute error (steps), and the false onset rate in pixels that stay dry
- In the STEPS rows, the deterministic field = the ensemble **mean**. This is why CSI stays low; judge STEPS by its Brier score.

### EXP-005 — Motion (extrap, 1 km, 40 cases)

| Motion | CSI(0.1) 9 / 28 / 56 | FAR(0.1) 9 / 56 | FSS(1mm,11km) 9 / 56 | onset hit rate | onset error (steps) | s/case |
|---|---|---|---|---|---|---|
| **LK** | **0.458 / 0.297 / 0.173** | **0.367** / 0.715 | 0.536 / 0.240 | **0.411** | **0.91** | **1.6** |
| VET | 0.397 / 0.254 / 0.170 | 0.425 / 0.712 | 0.493 / 0.257 | 0.246 | 1.02 | 23.4 |
| Proesmans | 0.383 / 0.232 / 0.159 | 0.429 / 0.710 | 0.517 / 0.238 | 0.164 | 1.49 | 5.8 |
| DARTS | 0.361 / 0.213 / 0.149 | 0.463 / 0.743 | 0.494 / 0.218 | 0.107 | 1.83 | 1.9 |
| (persistence) | 0.340 / 0.197 / 0.149 | 0.484 / 0.739 | 0.533 / 0.229 | 0 | – | 0 |

**LK** leads on every metric and is the fastest. Inside STEPS-20 @2km, VET and LK give the same Brier score (0.0185), which agrees with the finding in the literature that "the choice of motion method is secondary".

### EXP-006 — Methods (LK motion)

| Method | CSI(0.1) 9 / 28 / 56 | FAR(0.1) 9 / 56 | FSS(1mm,11km) 9 / 56 | onset hit rate | s/case | n |
|---|---|---|---|---|---|---|
| persistence | 0.340 / 0.197 / 0.149 | 0.484 / 0.739 | 0.533 / 0.229 | 0 | 0 | 40 |
| extrap | 0.458 / 0.297 / 0.173 | 0.367 / 0.715 | 0.536 / 0.240 | 0.411 | 1.6 | 40 |
| **S-PROG** | **0.495 / 0.343 / 0.216** | **0.293 / 0.643** | 0.520 / 0.167 | 0.360 | 3.0 | 40 |
| ANVIL | 0.445 / 0.294 / 0.173 | 0.343 / 0.704 | 0.550 / 0.253 | 0.393 | 7.6 | 40 |
| STEPS-10 (mean) | 0.432 / 0.278 / 0.161 | – | 0.430 / 0.137 | 0.374 | 6.7† | 40 |
| LINDA | 0.257 / 0.195 / 0.139 | – | 0.122 / 0.083 | 0.430 | 56† | 40 |

† Modal, 8 cores. Locally, 1 km STEPS takes ~13 s/case and ~3 GB; LINDA ~100 s/case. In the first attempt the process was killed because memory ran out.

### EXP-009 — Cross: resolution × members × motion (probability, same 40 cases)

P(R ≥ 0.1 mm/h) Brier (lower = better):

| Configuration | 9 | 19 | 28 | 37 | 47 | 56 min | s/case |
|---|---|---|---|---|---|---|---|
| STEPS-20 LK **1 km** | **0.0167** | **0.0190** | **0.0234** | **0.0244** | **0.0268** | **0.0281** | 10.4† |
| STEPS-10 LK 1 km | 0.0172 | 0.0197 | 0.0245 | 0.0256 | 0.0281 | 0.0295 | 6.7† |
| **STEPS-20 LK 2 km (operational)** | 0.0185 | 0.0203 | 0.0245 | 0.0254 | 0.0277 | 0.0289 | 2.4 |
| STEPS-10 LK 2 km | 0.0189 | 0.0210 | 0.0254 | 0.0265 | 0.0289 | 0.0302 | 2.5 |
| STEPS-20 VET 2 km | 0.0185 | 0.0208 | 0.0249 | 0.0257 | 0.0277 | 0.0286 | 6.6† |
| extrap LK 2 km (0/1) | 0.0282 | 0.0339 | 0.0410 | 0.0441 | 0.0481 | 0.0510 | 0.3 |
| TinyUNet P head (EXP-007) | 0.0281 | 0.0285 | 0.0312 | 0.0310 | 0.0312 | 0.0321 | – |

Deterministic 1 km vs 2 km comparison (same 10 cases): STEPS-10 1 km / 2 km onset hit rate 0.41 / 0.39, FSS@56 0.091 / 0.081. extrap at 2 km loses only −0.04 in CSI compared with 1 km.

**Result:**
- In probability, STEPS is clearly ahead; extrap's Brier score is 1.5–1.8× worse.
- 1 km is 5–10% better only in the first 20 min, at ~30× the cost.
- 10 → 20 members: −3%.

### Composite variants

Details: [ADR-002](../decisions/ADR-002-composite-and-qc.md). In the paired test, the LCA-first composite raises CSI at 9 min from 0.31 to 0.49 compared with "lowest", and lowers FAR from 0.62 to 0.30. LCA only gives 0.53.

### Limitations (full text)

- 2.5 days, one season, mostly light to moderate showers. The cases are correlated in time.
- Truth = the radar itself. There are no measurements in Girne for onset verification against ground truth (AWS).
- The main tables were produced with the "lowest" composite. Operations now use "priority", which is better in the paired test; so the tables may underestimate operational skill.

</details>
