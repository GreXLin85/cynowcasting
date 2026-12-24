# ADR-005: Radar calibration with a robust MFB against AWS, applied to intensity only

> **Decision:** We compute the radar offset as the median log-ratio of AWS matches over the last 72 hours, and apply it only to rain intensity.
>
> **Status:** accepted, corrected by EXP-010 · Evidence: [EXP-002/004](../experiments/EXP-002-004-calibration.md), [loulli-2024](../../research/papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-xband-gpm](../../research/papers/loulli-2025-xband-gpm-calibration.md)

## Why?
- In the literature the Cyprus [X-band](../glossary.md) radars read 9–20 dB lower than GPM. The bias changes over time.
- If the rain mask stays at raw ≥ 7 dBZ, the detection skill verified in the backtests stays valid.
- Applying the offset to the mask would make sea clutter, insects and noise look like rain.

## Trade-offs
- The detection threshold is ~0.5 mm/h of real rain. Very light drizzle may be missed.
- None of the 53 AWS are in Girne (Kyrenia). There is no local verification.

<details>
<summary>Details</summary>

### Context
In the literature the Cyprus X-band radars read 9–20 dB lower than GPM, and the bias changes over time. We have 10-minute rainfall from 53 AWS stations; none of them are in Girne, and many stations in the Troodos are blocked.

### Options
1. Fixed offset (literature).
2. Sum-ratio MFB (ΣG/ΣR).
3. **Median log-ratio MFB**, excluding high stations.
4. Add the offset to dBZ and widen the mask as well, or **apply the offset only to intensity**.

### Parameters
- `calibration.update()` runs after each new product. It computes `ofset = medyan 16·log10(G/R)` from the matched pairs of the last 72 hours. Pairs used: G ≥ 0.2 mm/10 min, R > 0, station ≤ 800 m.
- The offset is used only when there are **≥ 15 wet pairs and ΣG ≥ 5 mm**, and it is clipped to [−5, 20] dB. Otherwise the prior value **`CAL_PRIOR_DB = +10 dB`** is used; this is a cautious value between the low end of the literature and our first measurement (12.5 dB).
- **The offset only scales intensity.** The rain/no-rain mask stays at raw ≥ 7 dBZ (`dbz_to_rain(..., offset_db)`), for two reasons:
  1. All backtests (EXP-005…009) were run with this mask. The verified detection skill stays valid in operation.
  2. Applying +12 dB to the mask would lower the threshold to raw −5 dBZ; sea clutter, insects and noise would start to show up as rain.
- The composite cache is kept without the offset. When the calibration changes, the cache is not invalidated.

### Correction (EXP-010)
- STEPS also runs on raw (offset-free) rain. The members are scaled afterwards by 10^(offset/16), and the point P threshold is raised by the same factor (`meta.p_thr_mm_h`).
- Before, STEPS ran on offset input. Because the threshold jump in dB space grew, the wet area in the members widened and the point probability was inflated by ~50%.
- The verified probabilities (EXP-007/008/010) were obtained with raw input.

### Consequences
- The intensity classes (drizzle/light/moderate/heavy) are now close to ground measurements. The detection threshold, however, is around ~0.5 mm/h of real rain: raw 7 dBZ + 12 dB → ~0.6 mm/h. So very light drizzle may be missed. The "çisenti" ("drizzle") class will rarely appear in the interface.
- To monitor: `data/cache/calibration.json` (`offset_db`, `offset_sumratio_db`, `pod_raw`, `used`); log line `kalibrasyon: n_wet=… ofset=…`.
- Future: a cheap rain gauge in Girne (ESP32 + tipping bucket) would be the most valuable addition for local verification.

</details>
