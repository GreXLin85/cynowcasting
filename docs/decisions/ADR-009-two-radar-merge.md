# ADR-009: Merging the two radars in the composite (`union3500`)

> **Decision:** At each pixel we take the larger of LCA and PFO; PFO joins only if its beam is ≤ 3.5 km (or if LCA does not see the pixel).
>
> **Status:** accepted; superseded the composite decision of [ADR-002](ADR-002-composite-and-qc.md), ADR-002's other decisions still apply · Evidence: [EXP-020](../experiments/EXP-020-per-radar-tuning.md), [EXP-019](../experiments/EXP-019-polarimetry.md)

## Why?
- LCA reads ~9 dB lower than PFO. In the LCA-first composite, rain seen by PFO was thrown away.
- Forecast CSI 0.155 → 0.230, Brier 0.167 → 0.143 (test half).

## Trade-offs
- No measurable change in Girne (Kyrenia).
- PFO's interference and sea echo can now get into a larger area. Fix: [ADR-010](ADR-010-interference-filter.md).

<details>
<summary>Details</summary>

### Parameters
- At each pixel, the larger of LCA and PFO; PFO joins only if its beam is ≤ 3.5 km (or if LCA does not see the pixel).
- The rain threshold stays at raw 7 dBZ for both radars. No per-radar offset is added; MFB is computed on the merged field.
- Calibration uses the same composite as the engine.

### Rollback
1. `config.py`: `"composite": "priority"`
2. Rebuild the calibration pairs with this setting: [runbook, calibration after a composite change](../runbook.md#calibration-after-a-composite-change).
3. Restart the services:

```
systemctl --user restart cynowcast-run cynowcast-verify cynowcast-api
```

</details>
