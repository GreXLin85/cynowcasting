# EXP-020: Does per-radar tuning, or merging the two radars, improve the forecast?

> **Answer:** Lowering the LCA threshold did not help. Merging the two radars (`union3500`) raised CSI in the 60 min forecast from 0.155 to 0.230; the composite switched to it.
> Decision: [ADR-009](../decisions/ADR-009-two-radar-merge.md) · Code: `exp020_*.py` scripts (list below)

## What we tried

LCA reads clearly lower than PFO. First we confirmed this gap (median −9.3 dB).
Then we tried lowering the LCA threshold and merging the two radars per pixel.
The data was 980 frames (10–16 December), Netatmo + AWS. The first half was used for selection, the second half for testing.

## Result

60 min forecast, test half (312 cases, 13,832 station-forecasts). `priority` = the old LCA-first composite.

| Composite | POD | FAR | CSI | Brier |
|---|---|---|---|---|
| priority (old) | 0.169 | 0.354 | 0.155 | 0.167 |
| union | 0.259 | 0.325 | 0.230 | 0.143 |
| **union3500** | 0.258 | 0.321 | **0.230** (Δ +0.04…+0.11) | **0.143** (Δ −0.040…−0.009) |

No difference at the Girne (Kyrenia) gauge; the gain is in the south and west.

## Limitations

- A single week, few weather systems. The 3.5 km limit was chosen in advance, not scanned; in Girne there are too few samples to tell the two variants apart.
- The RainNet blend coefficients were fitted with the old composite and were not refitted.
- The clutter v2 map is from the same week; it is the same for both variants.

<details>
<summary>Method and full results</summary>

**Decision:** [ADR-009](../decisions/ADR-009-two-radar-merge.md)
**Scripts:** `exp020_extract.py` → `exp020_score.py`, `exp020_fusion.py`, `exp020_intensity.py`; forecast: `exp020_frames.py` → `modal_app.py::union` → `exp020_fcscore.py`
**Data:** 980 frames (10–16 December), Netatmo + AWS. The archive was split in two at the median time of the wet samples: first half for selection, second half for testing. Intervals are 90%, 6-hour block bootstrap.

### 1. The LCA–PFO gap is confirmed

- Median **−9.3 dB** over 281 frames (10th–90th percentile of frames −16.4…−3.1; daily median −5.8…−17.5).
- −5.5…−9.3 depending on distance from LCA.
- This does not match the −0.9 dB in ADR-002. That measurement used few frames from the first days and a different selection/QC. The cause was not separated out.

### 2. Lowering the LCA threshold does not help (rejected)

7 → 5 dBZ: CSI +0.002 in testing (−0.009…+0.014). Lower thresholds raise false alarms faster than hits.

### 3. Merging the two radars

Hourly detection, gauges seen by both radars, test half.

| Rule | POD | FAR | CSI |
|---|---|---|---|
| LCA ≥ 7 (old) | 0.33 | 0.44 | 0.261 |
| PFO ≥ 7 | 0.44 | 0.40 | 0.339 |
| **LCA ≥ 7 or PFO ≥ 7** | **0.68** | 0.44 | **0.446** (Δ +0.07…+0.28) |

### 4. 60 min forecast (312 cases, operational chain, 13,832 station-forecasts)

| Test half | POD | FAR | CSI | Brier |
|---|---|---|---|---|
| priority (old) | 0.169 | 0.354 | 0.155 | 0.167 |
| union | 0.259 | 0.325 | 0.230 | 0.143 |
| **union3500** | 0.258 | 0.321 | **0.230** (Δ +0.04…+0.11) | **0.143** (Δ −0.040…−0.009) |

- Points dry at t0: CSI 0.118 → 0.169.
- **North** (427 pairs, 66 wet): CSI 0.326 → 0.337; no difference in the test half.
- **Girne gauge** (145 forecasts, 37 wet): priority and union3500 are identical (POD 0.46, FAR 0.11, CSI 0.436).
- Unlimited union raised FAR to 0.25 → hence the PFO beam ≤ 3.5 km limit.
- PFO sees Girne from 4.6 km. The gain is not over Girne but in the south and west.

### 5. Intensity (test half, 610 wet station-hours)

| | MAE | MAE ≥ 2 mm |
|---|---|---|
| old composite + 14.1 dB (live setting) | 1.09 | 3.20 |
| union3500 + offset from the previous 72 hours | **0.98** | **2.71** |

This did not fix the low intensity in Girne; the northern offset went 12.16 → 11.93 dB.

### Bug found

`calibration.update()` used the `Options()` default ("lowest") instead of the engine's composite. It now uses `engine_options()`.

### Open work: interference lines

- There are straight > 50 dBZ rays coming out of the radar (e.g. 16 Dec 04:34 UTC, `results/exp020_harita.png`).
- Frames with ≥ 30 pixels at ≥ 50 dBZ: 73 → 83 over the whole area, 33 → 50 around the island (out of 980 frames; ducting may also be included).
- Mostly at night, 21–05 UTC.
- False alarms at the gauges did not increase. But the lines are visible on the map and risk a false "kuvvetli" ("heavy") alert.
- A continuity-along-the-ray filter should be tried.

**Cost:** Modal $1.89 (total ≈ $4.3 / $10).

</details>
