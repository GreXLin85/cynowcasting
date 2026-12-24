# ADR-004: The point forecast uses a neighbourhood probability and two-level wording

> **Decision:** We compute the point probability from the neighbourhood disc of the 20 members. At P ≥ 0.5 we say "başlıyor" ("starts"), between 0.2 and 0.5 we say "olabilir" ("may"), and we give the time as a range.
>
> **Status:** accepted · Evidence: [EXP-008](../experiments/EXP-008-point-events.md), [EXP-007 c](../experiments/EXP-007-ml.md#c-calibration-of-the-point-probability)

## Why?
- In EXP-008 the threshold matters much more than the neighbourhood. P is already calibrated (EXP-007), so the percentages are honest.
- A single threshold is bad: at 0.2 one warning in two is false; at 0.5 most onsets arrive without warning.
- The ranges cover 94–98% of observed onsets. The error of a single minute is typically 7–10 min.

## Trade-offs
- No single minute-precise value ("14 dk sonra" ("in 14 min")) is given.
- With a weak signal there is no firm sentence; only a probability and a time range.
- If the data is older than 40 min, no forecast is shown at all.

<details>
<summary>Details</summary>

**Sources:** [germann-2004](../../research/papers/germann-2004-probability-forecasts.md), [uncertainty-communication](../../research/ux/uncertainty-communication.md), [microcopy-tr](../../research/ux/microcopy-tr.md)

**Next:** The point probability is now computed with a STEPS + RainNet blend; the features use the same neighbourhood disc ([ADR-007](ADR-007-rainnet-blend.md)).

### Parameters
| Topic | Choice |
|---|---|
| Probability | P(τ) = share of R ≥ 0.1 mm/h within 20 members × disc(r); r(τ) = 2 km + 0.1 km/min·τ |
| Series | 0–60 min, 1 min steps, shifted by the data age (the series starts at "now"); leads are produced up to 80 min |
| "Başlıyor" ("Starts") | first crossing of P ≥ 0.5; range from the [P ≥ 0.2, P ≥ 0.7] crossings; at least 10 min, rounded to 5 min |
| "Olabilir" ("May") | 0.2 ≤ max P < 0.5; percentage (rounded to 10) and a time range |
| "Diniyor" ("Stopping") | P drops below 0.5; range [P < 0.7, P < 0.2] |
| Intensity | median over minutes with P ≥ 0.5; classes drizzle ≥ 0.1, light ≥ 0.5, moderate ≥ 2.5, heavy ≥ 7.6 mm/h (MFB-calibrated, [ADR-005](ADR-005-calibration.md)) |
| No data | age > 40 min, or more than half of the first 15 min not observed → "Tahmin sunulamıyor … yağmur olmadığı anlamına gelmez" ("Forecast unavailable … this does not mean there is no rain") |
| Stale | age > 25 min → warning colour, confidence ×0.7 |
| Confidence | P sharpness × observation coverage (× staleness), one level lower if the beam is > 3 km |

### Rationale (full text)
- In EXP-008 the threshold matters much more than the neighbourhood. P is already calibrated (EXP-007), so the percentages are honest.
- A single threshold leaves two bad options: 0.2 → one warning in two is false; 0.5 → most onsets arrive without warning. Two-level wording meets both needs: a firm sentence for a strong signal, a probability and a time for a weak one.
- The ranges cover 94–98% of observed onsets. So giving a range is better than giving a single minute.

### Rejected
- A single minute-precise value ("14 dk sonra" ("in 14 min")): the timing error is typically 7–10 min.
- ML calibration (Platt/logistic): did not improve the Brier score (EXP-007).

</details>
