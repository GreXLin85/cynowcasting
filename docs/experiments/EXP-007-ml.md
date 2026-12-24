# EXP-007: Can machine learning beat classic nowcast methods?

> **Answer:** Not with this data: the STEPS probability is both better and cheaper, and it is already calibrated. There is no ML in operation; the ready-made [RainNet](../glossary.md) stands out only in the first 10 min.
> Decision: [ADR-003](../decisions/ADR-003-nowcast-method.md) · Code: `experiments/exp007_ml_cpu_bench.py`, `experiments/modal_app.py::ml`, `experiments/exp007_calibration.py`

## What we tried

We asked three questions. Which deep models run on a CPU? Does a model trained on the local archive, or a ready-made one, beat the classic methods? Does the STEPS probability benefit from statistical calibration? The GPU trials ran on Modal (A10G), on the same 40 cases.

## Result: RainNet is good in the first 10 min, then falls behind

Leave-one-day-out 3-fold cross-validation, 2 km:

| Method | CSI(0.1) 9 / 28 / 56 min | FAR(0.1) 9 / 56 | Onset hit rate |
|---|---|---|---|
| extrap/LK @2km | 0.420 / 0.271 / 0.171 | 0.441 / 0.726 | 0.386 |
| STEPS-20 @2km (ensemble mean) | 0.378 / 0.264 / 0.162 | 0.472 / 0.774 | 0.353 |
| TinyUNet (from scratch) | 0.057 / 0.022 / 0.010 | 0.514 / 0.867 | 0.005 |
| **RainNet (DWD, as is)** | **0.486** / 0.281 / 0.137 | **0.213** / **0.394** | 0.178 |
| RainNet-ft | 0.471 / 0.253 / 0.145 | 0.236 / 0.423 | 0.151 |

In probability, the Brier score of STEPS-20 (0.0185 at 9 min) is better than TinyUNet (0.0281) and extrap (0.0282).

## Limitations

- Only a 2.5-day archive, ~200 training samples. Training from scratch collapsed to "no rain".
- RainNet was trained on a different climate and cadence (DWD, 5 min; ours is 9.3 min).
- To be tried again once the archive holds a few rainy weeks.

<details>
<summary>Method and full results</summary>

### Questions and files

- Questions: (a) Which deep models run on this hardware? (b) Can an ML model trained on a 2.5-day local archive beat the classic methods? (c) Does the ensemble probability benefit from statistical calibration?
- Scripts: `experiments/exp007_ml_cpu_bench.py` (a), `experiments/modal_app.py::ml` (b, Modal A10G GPU), `experiments/exp007_calibration.py` (c; the sample is produced by `exp008_point_events.py`)
- Raw results: `experiments/results/modal_ml.json`, `exp007_calibration.json`, `exp007_samples.npz`
- Decision: [ADR-003](../decisions/ADR-003-nowcast-method.md) (ML not put into operation)

### a) CPU feasibility (random weights, 256², torch, 6 threads)

| Model | Parameters | Forward pass | 60 min |
|---|---|---|---|
| RainNet (DWD architecture) | 31.4 M | 0.92 s/step | ~11 s (12 recursive steps), ~0.84 GB |
| TinyUNet (w=16) | 0.5 M | fast | 12 outputs directly |
| DGMR generator (TF-Hub UK, from the research card) | – | ~19 s/member | not practical for an ensemble |

### b) GPU trial (Modal, A10G; leave-one-day-out 3-fold cross-validation, same 40 cases)

Setup:
- Training window: gap-free 4+6 frame sequences outside the test day (148–198 samples).
- Evaluation mask: extrap's advected observation mask; scoring is the same as `eval/backtest.py`.
- Models:
  - **TinyUNet (w=32)**, from scratch, 2 km. Input: 4 log-rain + observation mask. Output: 6 log-rain + 6 P(≥0.1) logits. Masked L1 + BCE, 40 epochs, rotation/flip augmentation.
  - **RainNet (DWD)**: the Zenodo 3630429 Keras weights were ported to torch (conv HWIO→OIHW, layer order one-to-one). Used as is, 6 recursive steps at 1 km; our cadence is 9.3 min, DWD's is 5 min.
  - **RainNet-ft**: the same model, fine-tuned on our data for 3 epochs, single step (log-cosh, lr 1e-4).

| Method | CSI(0.1) 9 / 28 / 56 min | FAR(0.1) 9 / 56 | FSS(1 mm, 11 km) 9 / 56 | Onset hit rate |
|---|---|---|---|---|
| extrap/LK @2km | 0.420 / 0.271 / 0.171 | 0.441 / 0.726 | 0.382 / 0.257 | 0.386 |
| STEPS-20 @2km (ensemble mean) | 0.378 / 0.264 / 0.162 | 0.472 / 0.774 | 0.315 / 0.081 | 0.353 |
| TinyUNet (from scratch) | 0.057 / 0.022 / 0.010 | 0.514 / 0.867 | 0 / 0 | 0.005 |
| **RainNet (DWD, as is)** | **0.486** / 0.281 / 0.137 | **0.213** / **0.394** | **0.498** / 0.039 | 0.178 |
| RainNet-ft | 0.471 / 0.253 / 0.145 | 0.236 / 0.423 | 0.391 / 0.015 | 0.151 |

P(R ≥ 0.1) Brier (same valid pixels):

| Lead (min) | 9 | 19 | 28 | 37 | 47 | 56 |
|---|---|---|---|---|---|---|
| **STEPS-20 probability** | **0.0185** | **0.0203** | **0.0245** | **0.0254** | **0.0277** | **0.0289** |
| TinyUNet probability head | 0.0281 | 0.0285 | 0.0312 | 0.0310 | 0.0312 | 0.0321 |
| extrap (0/1) | 0.0282 | 0.0339 | 0.0410 | 0.0441 | 0.0481 | 0.0510 |

Findings:
- **Training from scratch with ~200 samples collapsed to "no rain".** The base rate is ~5%, and the model learns the easiest solution. Meaningful training needs a local archive of at least a few rainy weeks.
- **The ready-made RainNet** is the best deterministic model in the first 10 min, even though it was trained on a different climate and cadence: false alarms are halved. But it blurs over the recursive steps and is worse than extrap after 30 min. Its onset hit rate is low because it smooths the edges.
- Fine-tuning with 2.5 days gained nothing (overfitting).
- Cost: 3 folds × ~10 min A10G + CPU runs, ~$1–2 in total.

### c) Calibration of the point probability

- Sample: 72,000 point–lead pairs, 40 cases. Target: 3×3 km mean ≥ 0.1 mm/h; base rate 0.049.
- Validation: 4 blocks contiguous in time.

| Model | Brier | BSS (vs climatology) | AUC |
|---|---|---|---|
| extrap neighbourhood fraction (deterministic baseline) | 0.0364 | 0.223 | 0.882 |
| **raw STEPS neighbourhood P** | **0.0334** | **0.286** | 0.906 |
| logistic (Platt) | 0.0337 | 0.281 | 0.897 |
| logistic, 5 features (P, pixel P, lead, wet now, distance) | 0.0337 | 0.280 | **0.913** |

Reliability of the raw probability (bin → observed frequency): 0.1–0.2 → 0.145 · 0.3–0.4 → 0.325 · 0.5–0.6 → 0.576 · 0.7–0.8 → 0.786 · 0.9–1.0 → 0.939. **Already calibrated**; ML calibration is unnecessary. The percentages the product shows can be used directly.

### Result and next steps

- No ML in operation; the STEPS probability is both better and cheaper.
- As the archive grows (a few rainy weeks), these will be tried again:
  1. a RainNet blend for the first 10–20 min
  2. fine-tuning on local data
  3. an L-CNN-style growth/decay correction (see [ritvanen-2023](../../research/papers/ritvanen-2023-lcnn.md))

  The infrastructure is ready: `modal run experiments/modal_app.py::ml`.

</details>
