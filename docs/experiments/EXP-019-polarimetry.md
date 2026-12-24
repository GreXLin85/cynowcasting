# EXP-019: Do the radar's unused channels (ZDR, KDP, ΦDP) improve intensity?

> **Answer:** No, it did not go live. KDP ranks rain better, but its hourly error is larger; and Girne (Kyrenia) is seen by LCA anyway. Side finding: LCA reads ~9.5 dB lower than PFO.
> Decision: [ADR-009](../decisions/ADR-009-two-radar-merge.md) (one piece of evidence) · Code: `exp019_polarimetric.py`, `exp019_selfcal.py`, `exp019_score.py`

## What we tried

First we checked the state of the polarimetric channels of both radars ([LCA / PFO](../glossary.md)): only PFO's ΦDP is clean.
From PFO's KDP we derived a calibration independent of the gauges.
Then we scored KDP-based rain at PFO against ground gauges over 541 wet station-hours.

## Result

PFO, < 60 km and beam < 2 km; 541 wet station-hours.

| Estimator | Correlation | Total ratio | MAE wet (mm) | MAE ≥ 2 mm |
|---|---|---|---|---|
| Z + 14.1 dB (current) | 0.58 | 0.78 | **1.29** | **2.62** |
| Z + 10.3 dB | 0.58 | 0.45 | 1.31 | 2.84 |
| KDP | **0.70** | 0.80 | 1.56 | 3.04 |
| Blend (KDP ≥ 0.6) | 0.66 | 0.87 | 1.46 | 2.93 |

Blend − current ΔMAE = +0.17 mm (90%: −0.04…+0.30).

## Limitations

- LCA's ~20 dB gap is a **preliminary finding**. Attenuation was not separated out.
- The KDP calibration interval covers only sampling uncertainty; coefficient error is not inside this interval.
- Scoring was done only at PFO's near, low-beam points.

<details>
<summary>Method and full results</summary>

**Scripts:** `exp019_polarimetric.py`, `exp019_selfcal.py`, `exp019_score.py` · **Result:** `experiments/results/exp019.json`

### State of the channels

| | Larnaca (LCA) | Paphos (PFO) |
|---|---|---|
| ΦDP scatter (5 km segment) | 84.5° → noise, unusable | 3.9° → clean, **sign reversed** |
| Zh − Zv (raw file) | 21 dB (13–25, unstable) | 13.6 dB (13.2–14.1, stable) |
| ZDR in the file | stuck at the ceiling (6.35) | stuck at the ceiling (6.35) |

### Calibration (independent of the gauges)

- Ratio of the KDP measured at PFO to the KDP expected from Zh: gap of **10.3 dB** (90%: 10.0–10.6; sampling uncertainty only).
  Assumption: R = 15.81·KDP^0.80 and Z = 200·R^1.6. Coefficient error is not inside this interval.
- Where both radars see the same place (|Δh| < 250 m, < 2.5 km), LCA reads **9.5 dB lower** than PFO (30 frames; 10th–90th percentile of frames −13.1…−3.0).
- Together, these suggest LCA's gap may be ~20 dB. The engine applies 14.1 dB to both.
- Attenuation was not separated out; this is a **preliminary finding**.

### Against ground gauges: interpretation

- KDP ranks rain better and gets the total right without tuning. But its hourly error is larger (noise).
- Blend − current ΔMAE = +0.17 mm (90%: −0.04…+0.30).
- **Decision:** not put live. Because LCA sees Girne, KDP also has no direct benefit for Girne.

### Next step (proposed)

- A separate offset and a **separate rain threshold** per radar.
- The threshold (7 dBZ raw) is the same for both radars. If LCA reads 9.5 dB low, this may be one reason light rain is missed in Girne (hypothesis, not tested).
- EXP-016's factor that lowers northern intensity (×0.76) should be re-evaluated along with this.
- While the Girne gauge showed 18–36 mm/h, the engine said ~4 mm/h (two events, point vs pixel comparison).

</details>
