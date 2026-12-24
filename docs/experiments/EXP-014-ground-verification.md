# EXP-014: Do the radar and the 1-hour forecast see the rain that falls on the ground?

> **Answer:** The radar sees ~half of the hours in which a station reports rain (POD 0.54). The forecast still shows skill (BSS 0.12); the operational settings did not change.
> Decision: no ADR (settings unchanged) · Code: `experiments/exp014_ground_verify.py`

## What we tried

All earlier scores were measured against the radar itself (EXP-005…013).
This time we used hourly [SYNOP](../glossary.md) reports from 14 Cyprus stations as independent observations: 741 reports, 76 wet hours.
We compared the radar's analysis at that moment, and the engine's forecast from 1 hour earlier, with these observations.

## Result

All stations, 741 reports (76 wet). Terms: [POD, FAR, CSI](../glossary.md).

| Model | POD | FAR | CSI | BSS |
|---|---|---|---|---|
| radar analysis (observation time) | 0.54 | 0.66 | 0.27 | — |
| **forecast, blend** P≥0.2 | 0.37 | 0.44 | **0.29** | **0.12** |
| forecast, blend P≥0.5 | 0.20 | 0.44 | 0.17 | 0.12 |
| forecast, pure STEPS P≥0.5 | 0.22 | 0.51 | 0.18 | 0.06 |
| persistence 2 km | 0.24 | 0.55 | 0.18 | −0.17 |

The forecast's CSI is as high as the radar's "current" CSI. Improvement must come from the radar's view first.

## Limitations

- 3 days, 76 wet hours. Girne (Kyrenia) has only 4 wet hours; no Girne-specific conclusion can be drawn.
- SYNOP ww timing does not match the radar window exactly. Read false-alarm and miss rates as relative.
- Tuning thresholds does not solve the problem. The limit is the basic mismatch between radar and point measurement.

<details>
<summary>Method and full results</summary>

### Files

- Script: `experiments/exp014_ground_verify.py`
  - Forecasts were produced on Modal with `modal_app.py::ground`. Free memory was not enough locally (see "Note" below).
- Results: `experiments/results/exp014.json`, forecast cache `exp014_fc.npz`
- Live counterpart: `cynowcast.verify` (see runbook "Ground verification")

### Question

All scores so far were measured against the radar itself (EXP-005…013). Against a ground observation independent of the radar:

1. Does the radar see the rain falling at a station?
2. Does the engine's forecast from 1 hour earlier know about it?

### Setup

- **Observation:** hourly SYNOP from OGIMET, 2026-12-10 01:00 … 12-12 18:00.
  - 14 stations: 10 in the north (including Girne 17510), 4 in the south.
  - "Wet" = present weather (ww) reports rain at the station in the last ~1 hour (20–27, 50–99; wawa at automatic stations).
  - ix=2 (no significant weather) → dry. ww=29 → uncertain, excluded.
  - In total **741 reports, 76 wet hours**. Girne has only **4** wet hours.
- **Radar analysis:** raw R ≥ 0.1 mm/h within 2 km of the station in the (T−60, T] frames (the operational "rain present" threshold).
- **Forecast:** t0 = the last frame before T−60 min. Operational path: STEPS 20 members + RainNet blend + `point_series`.
  - P_hour = max(P, 0…60 min). Pure STEPS was also computed for comparison.
- **Persistence:** is there rain within 2 / 10 km of the station at t0?

### Full results

| Group | Model | n (wet) | hit / miss / false alarm | POD | FAR | CSI | BSS |
|---|---|---|---|---|---|---|---|
| all | radar analysis (observation time) | 741 (76) | 41 / 35 / 78 | 0.54 | 0.66 | 0.27 | — |
| all | **forecast, blend** P≥0.2 | 741 (76) | 28 / 48 / 22 | 0.37 | 0.44 | **0.29** | **0.12** |
| all | forecast, blend P≥0.5 | 741 (76) | 15 / 61 / 12 | 0.20 | 0.44 | 0.17 | 0.12 |
| all | forecast, pure STEPS P≥0.5 | 741 (76) | 17 / 59 / 18 | 0.22 | 0.51 | 0.18 | 0.06 |
| all | persistence 2 km | 741 (76) | 18 / 58 / 22 | 0.24 | 0.55 | 0.18 | −0.17 |
| north (Northern Cyprus) | radar analysis | 589 (66) | 34 / 32 / 67 | 0.52 | 0.66 | 0.26 | — |
| north (Northern Cyprus) | forecast, blend P≥0.2 | 589 (66) | 22 / 44 / 18 | 0.33 | 0.45 | 0.26 | 0.09 |
| south | radar analysis | 152 (10) | 7 / 3 / 11 | 0.70 | 0.61 | 0.33 | — |
| south | forecast, blend P≥0.2 | 152 (10) | 6 / 4 / 4 | 0.60 | 0.40 | 0.43 | 0.33 |
| Girne 17510 | radar analysis | 57 (4) | 3 / 1 / 12 | 0.75 | 0.80 | 0.19 | — |
| Girne 17510 | forecast, blend P≥0.5 | 57 (4) | 2 / 2 / 3 | 0.50 | 0.60 | 0.29 | −0.09 |

BSS is computed against the sample's own wet fraction (climatology). The radar analysis is 0/1, so BSS is meaningless for it.

**Radar analysis by station** (hit / miss / false):

| Region | Station | Result |
|---|---|---|
| South | Larnaca | 5/0/0 |
| North | Nicosia (Lefkoşa) | 7/2/8 |
| North | Girne | 3/1/12 |
| North | Geçitkale | 4/2/10 |
| North-west | Güzelyurt | 1/4/3 |
| North-west | Lefke | 3/8/1 |
| North-west | Yeşilırmak | 1/5/6 |
| Karpaz | Dipkarpaz | 7/6/4 |
| Karpaz | Yenierenköy | 4/3/8 |

**Threshold / radius sensitivity** (radar analysis):

| Setting | CSI |
|---|---|
| r = 0 km, 0.1 mm/h | 0.26 |
| **r = 2 km, 0.1 mm/h (operational)** | **0.27** |
| r = 2 km, 0.3 mm/h | 0.29 |
| r = 5 km, 0.3 mm/h, ≥ 2 frames | 0.28 |
| r = 2 km, 1 mm/h | 0.15 |

Raising the threshold drops POD quickly. In most hours with rain on the ground, the radar sees only very weak echo.

### Findings

1. **The radar sees ~half of the hours with rain on the ground.** POD 0.54; 0.52 in the north, 0.70 in the south.
   - Misses cluster at the edges of the range: the north-west (Güzelyurt, Lefke, Yeşilırmak: 5 of 22 wet hours) and Karpaz.
   - Stations close to the radar with a clear view do well (Larnaca 5/5, Nicosia 7/9).
   - Girne 3/4; too few samples.
2. **False alarms are high** (FAR 0.66). There are several reasons:
   - ww is tied to the observation time (~HH−10 min), while the radar window is 60 min.
   - The observer may miss light or short rain.
   - Virga / evaporating rain and sea echoes.
   - Girne has 12 "radar wet / station dry" hours. These should later be separated using Netatmo.
3. **Tuning thresholds does not solve the problem.** The current setting (2 km, 0.1 mm/h) is on par with the best combinations. The limit is the basic mismatch between radar and point measurement: beam height, coverage and sampling.
4. **The 1-hour forecast shows skill against ground observations too.**
   - BSS 0.12; persistence is negative.
   - The forecast's CSI (0.29) is as high as the radar's "current" CSI (0.27). The forecast has hit the limit of what the radar sees. Improvement must come from the radar's view first.
5. **The RainNet blend is confirmed by independent observations.**
   - BSS 0.06 → 0.12.
   - In the south, false alarms 9 → 1 (FAR 0.69 → 0.20).
   - The gain in EXP-010 does not come only from the radar-vs-radar comparison.

### Constraints

- 3 days, 76 wet hours. Girne has only 4 wet hours; no Girne-specific conclusion can be drawn.
- The SYNOP ww time definition does not match the radar window exactly. Read false-alarm and miss rates as relative, not absolute.
- **Note (memory):** While the operational service (~2 GB) is running, a second operational forecast path exhausts memory locally.
  - In the first two attempts, the kernel killed both the test and the `cynowcast-run` service. The service restarted on its own.
  - Later attempts were limited with `systemd-run --scope -p MemoryMax=…`. The heavy part moved to Modal (~$0.1).
  - From now on, run heavy local experiments only inside a memory-limited scope.

### Decision and next steps

- The operational settings did not change. Threshold tuning is not justified; the blend is confirmed.
- **Live verification is on:**
  - every product is logged at 93 points (SYNOP, Netatmo, AWS, Girne)
  - SYNOP is collected by `cynowcast-verify`
  - report: `uv run python -m cynowcast.verify.report`
- The interface should lower confidence for the north-west and Karpaz. In these areas the radar does not see most of the rain on the ground. Candidate: a confidence statement based on `quality`/beam height.
- Re-examine the "radar wet / station dry" hours in Girne after a few rainy days. Use Netatmo's 5 min measurements.

</details>
