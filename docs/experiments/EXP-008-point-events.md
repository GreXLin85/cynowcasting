# EXP-008: Which neighbourhood and threshold should we use to say "Yağmur X dk içinde başlıyor" ("Rain starts in X min")?

> **Answer:** The probability threshold is decisive; the neighbourhood radius is secondary. Two levels were put in place: P ≥ 0.5 "başlıyor" ("starts"), 0.2 ≤ P < 0.5 "olabilir" ("may"); neighbourhood R0 = 2 km, RK = 0.1 km/min.
> Decision: [ADR-004](../decisions/ADR-004-point-events.md) · Code: `experiments/exp008_point_events.py`, `point/events.py`

## What we tried

In 40 cases, at random points that were dry at t0, we derived when rain would start from the STEPS-20 probability. We swept the radius of the neighbourhood disc and the probability threshold. We compared the result with 1149 observed onsets, and also checked whether the given time ranges covered the onset.

## Result: P ≥ 0.2 gives the highest CSI, P ≥ 0.5 the fewest false alarms

R0 = starting radius, RK = growth per minute. [CSI](../glossary.md), [FAR](../glossary.md):

| R0 km | RK km/min | P threshold | POD | FAR | CSI | \|Δt\| min | range coverage |
|---|---|---|---|---|---|---|---|
| 1 | 0 | **0.2** | 0.480 | 0.535 | **0.309** | 9.5 | 0.94 |
| **2** | **0.1** | **0.2** | 0.450 | 0.515 | 0.304 | 9.2 | 0.94 |
| 2 | 0 | 0.3 | 0.339 | 0.472 | 0.260 | 7.7 | 0.96 |
| **2** | **0.1** | **0.5** | 0.161 | 0.307 | 0.150 | 6.3 | 0.98 |

## Limitations

- At P ≥ 0.2, one "geliyor" ("coming") warning in two is false (FAR 0.52).
- At P ≥ 0.5, only ~15% of onsets are caught in advance.
- The timing error is ~1 step (7–10 min). The given ranges cover 94–98% of onsets, and are even a little wide.

<details>
<summary>Method and full results</summary>

### Question and files

- Question: Which neighbourhood and which probability threshold should be used to say "Yağmur X dk içinde başlıyor" at a point? Are the given ranges honest?
- Script: `experiments/exp008_point_events.py` (on Modal: `modal run experiments/modal_app.py::point`)
- Raw result: `experiments/results/exp008.json`; the same run also produces the EXP-007 sample.
- Decision: [ADR-004](../decisions/ADR-004-point-events.md)

### Setup

- 40 cases (≥ 0.3% of the area wet at t0), STEPS-20 LK @2km.
- In each case, ≤ 300 random points that are dry and observed at t0, 2–60 km from the nearest rain, where both forecasts are valid.
- **Observed onset:** the first lead step where the 3×3 km mean is ≥ 0.1 mm/h.
- **Forecast onset:** the first step with P ≥ threshold. P = share of R ≥ 0.1 within (members × disc); disc radius r(τ) = R0 + RK·τ.
- **Grid:** R0 ∈ {1, 2, 4} km × RK ∈ {0, 0.1, 0.2, 0.4} km/min × threshold ∈ {0.2 … 0.6}.
- **Range coverage:** is the observed onset within [first step with P ≥ threshold−0.2, first step with P ≥ threshold+0.2] ±1 step?
- 1149 observed onsets in total.

### Result (selected rows)

| R0 km | RK km/min | P threshold | POD | FAR | CSI | \|Δt\| min | range coverage |
|---|---|---|---|---|---|---|---|
| 1 | 0 | **0.2** | 0.480 | 0.535 | **0.309** | 9.5 | 0.94 |
| 2 | 0 | 0.2 | 0.466 | 0.533 | 0.305 | 9.2 | 0.94 |
| **2** | **0.1** | **0.2** | 0.450 | 0.515 | 0.304 | 9.2 | 0.94 |
| 2 | 0.2 | 0.2 | 0.428 | 0.518 | 0.293 | 9.3 | 0.95 |
| 4 | 0.4 | 0.2 | 0.387 | 0.507 | 0.277 | 11.1 | 0.96 |
| 2 | 0 | 0.3 | 0.339 | 0.472 | 0.260 | 7.7 | 0.96 |
| **2** | **0.1** | **0.5** | 0.161 | 0.307 | 0.150 | 6.3 | 0.98 |
| 2 | 0.2 | 0.5 | 0.138 | 0.288 | 0.130 | 6.8 | 0.98 |

Findings:
- **The neighbourhood radius is secondary**: changing R0 and RK moves CSI by ±0.01–0.03.
- **The threshold is primary.** P ≥ 0.2 gives the highest CSI, but one "geliyor" warning in two is false (FAR 0.52). At P ≥ 0.5 the warnings are more reliable (FAR 0.29–0.35), but they catch only ~15% of onsets in advance.
- The timing error is ~1 step (7–10 min). The proposed ranges cover 94–98% of observed onsets; the ranges are honest, even a little wide.
- According to EXP-007, P is already calibrated. So "P ≥ 0.5" really means "fifty-fifty".

### Decision applied

Two levels (`point/events.py`):
1. **P ≥ 0.5** → "Yağmur 10–20 dk içinde başlıyor" ("Rain starts in 10–20 min"). The range is built from the P 0.2 / 0.5 / 0.7 crossings, is at least 10 min wide and is rounded to 5 min.
2. **0.2 ≤ P < 0.5** → "Yağmur olabilir · Olasılık en çok %40 · 10–30 dk içinde" ("Rain possible · Probability at most 40% · within 10–30 min").

Neighbourhood: **R0 = 2 km, RK = 0.1 km/min**. Close to the best in CSI; also safer than 1 km for the user's location and the composite grid (2 km).

</details>
