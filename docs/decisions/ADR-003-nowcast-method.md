# ADR-003: STEPS ensemble + Lucas–Kanade for the nowcast, 2 km, 20 members

> **Decision:** We forecast rain with [STEPS](../glossary.md) on a 2 km grid, with LK motion, as a 20-member ensemble.
>
> **Status:** accepted; the point probability later moved to a STEPS + RainNet blend with [ADR-007](ADR-007-rainnet-blend.md) · Evidence: [EXP-005/006/009](../experiments/EXP-005-006-009-motion-method-cross.md), [EXP-007](../experiments/EXP-007-ml.md)

## Why?
- The product gives a probability. The probability from the STEPS members gave the best Brier score (0.0185 at 9 min).
- LK is the best and fastest motion method (1.6 s). VET is equal but 15× slower.
- At 2 km a full cycle takes ~11–20 s and ~1.6 GB. The machine has no GPU and ~4 GB of free RAM.

## Trade-offs
- 1 km is 5–10% better in the first 20 min, but carries a memory risk (an OOM happened in the experiment).
- RainNet was better in the first 10 min; at the time torch did not fit within the disk limit.
- Tested only with 2.5 days of winter data. No convective summer events.

<details>
<summary>Details</summary>

**Source cards:** [pulkkinen-2019](../../research/papers/pulkkinen-2019-pysteps.md), [bowler-2006](../../research/papers/bowler-2006-steps.md), [seed-2003](../../research/papers/seed-2003-sprog.md), [ayzel-2019](../../research/papers/ayzel-2019-rainymotion.md), [rainnet](../../research/libraries/rainnet.md)

### Context
The product asks, for one point, "is rain starting, and when?", and the answer is given as a probability ([ADR-004](ADR-004-point-events.md)). So the main metrics are the **P(R ≥ 0.1 mm/h) Brier score** and onset accuracy. Deterministic CSI is secondary. Hardware: 6 cores, ~4 GB free RAM, no GPU; scan interval 9.3 min.

### Evidence summary (40 cases, 2026-12-10 … 12-12; tables in the EXP document)
| Question | Result |
|---|---|
| Motion | **LK**: with extrap, CSI(0.1)@9/28/56 0.46/0.30/0.17 and onset hit rate 0.41 → best and fastest (1.6 s). VET 0.40/0.25/0.17 (23 s); DARTS and Proesmans weaker. In STEPS-20@2km, VET ≈ LK (Brier 0.0185 vs 0.0185). |
| Deterministic | S-PROG has the highest CSI (0.50/0.34/0.22) and the lowest FAR, but gives no uncertainty. ANVIL ≈ extrap. LINDA is very slow (56–100 s) and weak at the 0.1 mm/h threshold (0.26/0.20/0.14). |
| Probability | **P from the STEPS members has the best Brier**: 2 km/20 members 0.0185 → 0.0289 (9 → 56 min). Extrap 0/1 0.028 → 0.051, TinyUNet probability head 0.028 → 0.032. |
| Resolution | 1 km/20 members 0.0167 → 0.0281: 5–10% better in the first 20 min, equal after that. Cost: 1 km ~60–165 s and ~3 GB; 2 km ~11–20 s (operational, full cycle) and ~1.6 GB. |
| Member count | 10 → 20 members: Brier −3%, cost ×2 (negligible at 2 km). |
| ML | The pre-trained RainNet (DWD) is best in CSI in the first 10 min (0.49, extrap 0.42), but after 30 min it blurs and falls behind. Fine-tuning and training from scratch fail with 2.5 days of data. |
| Calibration | The raw STEPS neighbourhood probability is already reliable (reliability curve on the diagonal). Logistic and multivariate calibration do not improve the Brier score. |

### Parameters
`config.ENGINE`: `method="steps"`, `motion="LK"`, `n_ens=20`, `scale=2`. STEPS runs on the 2 km grid, and the result is upsampled to 1 km. In a dry area, or with fewer than 3 past frames, persistence is used.

### Rejected / deferred
- **1 km STEPS**: slightly higher skill, but memory is a risk on this machine (one OOM happened during the experiment). On a stronger server, `scale=1, n_ens=10` is recommended: Brier 0.0172, ~7 s (8 cores).
- **RainNet blend (RainNet for the first 10 min, then STEPS)**: there is a real gain in the first step, but torch (~2 GB) does not fit within the disk limit and RainNet does not produce a probability. To be re-evaluated when the data and disk grow.
- **LINDA**: slow and weak on this dataset.
- **VET**: equal to LK, 15× slower.

### Limitations
The evaluation used 2.5 days of winter data (mostly light to moderate showers). There are no convective summer events; the radars are mostly off in summer. As the archive grows, `experiments/exp_main.py` and `modal_app.py` should be run again.

### Update
The point probability is now computed with a logistic STEPS + RainNet blend: [ADR-007](ADR-007-rainnet-blend.md). The STEPS members are still used as before for intensity and the map.

</details>
