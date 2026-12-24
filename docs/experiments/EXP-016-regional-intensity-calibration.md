# EXP-016: Is the general calibration offset right for intensity in the north?

> **Answer:** In the north the offset came out ~7 dB lower (8.3 dB, vs ~16 dB in the south), but from only 15 pairs. The northern offset is applied with shrinkage towards the general value, based on the data: 12.5 dB today.
> Decision: applied, no ADR (`calibration_regional.py`) · Code: `experiments/exp016_regional_cal.py`

## What we tried

The general [MFB](../glossary.md) offset (≈14 dB) is computed only from the DoM AWS in the south.
We used Netatmo and AWS gauges to test whether the same offset is right in the north (Girne (Kyrenia)/Nicosia (Lefkoşa)).
Trigger: on the evening of 13 December, the first live alert said "hafif" ("light"), and the user reported "orta" ("moderate").

## Result

| Group | Pairs | Stations | Offset (dB) | 90% CI |
|---|---|---|---|---|
| Netatmo north (lat > 35.1) | 15 | 5 | **8.3** | 3.6 – 14.0 |
| Netatmo south | 33 | 10 | 15.7 | 12.0 – 20.9 |
| AWS (all in the south) | 141 | 47 | 16.0 | 12.5 – 17.4 |
| AWS < 40 km | 101 | 34 | 17.5 | 16.0 – 19.0 |

In the south, Netatmo and AWS agree (15.7 ≈ 16.0). So Netatmo gauges are a reliable second source.

## Limitations

- The north has only 15 pairs; the confidence interval is wide.
- The gap on the evening of 13 December came more from forecast smoothing than from calibration. This experiment does not fix that.
- User intensity reports ("hafif"/"orta"/"kuvvetli", light/moderate/heavy) are not numeric yet. They are not used for calibration, only for verification.

<details>
<summary>Method and full results</summary>

### Files

**Script:** `experiments/exp016_regional_cal.py` · **Result:** `experiments/results/exp016.json`

### Question

The general MFB offset (≈14 dB) is computed only from the DoM AWS in the south. Is the same offset right in the north (Girne/Nicosia)?
Trigger: on the evening of 13 December, the first live alert said "hafif", and the user reported "orta".

### Setup

- Input: EXP-015 point extraction, variant B (operational clutter v2), raw R (no offset), 12-09 23:53 → 12-13 21:05.
- Hourly pair: G = Netatmo h1 or AWS sum of 6×10 min; R = mean raw R at the point across the products in that hour.
- Wet pair: G ≥ 0.3 mm and R > 0.05.
- Offset = 10·1.6·median log10(G/R). 90% confidence interval by bootstrap (1000).

### Findings

- In the south, Netatmo and AWS agree (15.7 ≈ 16.0): Netatmo gauges are a reliable second source.
- In the north, the offset is ~7 dB **lower** → the general offset overstates northern intensity. This is the expected direction; it was noted in ADR-005.
- But there are only 15 pairs, and the confidence interval is wide.
- This evening in Girne, the calibrated radar showed 3.4–7.5 mm/h (moderate) between 19:13 and 20:00 UTC.
- The "hafif" alert, however, came from the forecast 30 min earlier (the ensemble median was weak). So this evening's gap came more from forecast smoothing than from calibration.

### Decision (applied)

- `calibration_regional.py`: the northern offset is applied with **shrinkage**, based on the data: `g + w·(estimate − g)`, `w = n/(n+30)`, 0 if n < 10.
  Today: n = 15 → w = 0.33 → northern offset 12.5 dB (−1.6 dB from the general value; intensity ×0.79).
- It applies only to **point intensity** (API `r_p10/50/90`). The probability threshold and the map frames do not change.
- The latitude transition is smooth: 35.05 → 35.15.
- Pairs accumulate live (`obs_raw` + Netatmo h1 in the `verify/fc` log; the verify loop runs every 30 min). The last 30 days are used.
- User intensity reports ("hafif"/"orta"/"kuvvetli") are not numeric yet → they are not used for calibration, only for verification.

### Open issues

- Revisit once the pair count passes ~60 (w ≥ 0.67). If the estimate is still around 8–9 dB, the weight limit can be removed.
- The forecast intensity (ensemble median) staying systematically below observations is a separate problem (smoothing). This experiment does not fix that.

</details>
