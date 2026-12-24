# ADR-010: PFO interference filter (`rfi`)

> **Decision:** We filter interference from external transmitters in polar space, before gridding, for both radars.
>
> **Status:** accepted; closes the problem opened by [ADR-009](ADR-009-two-radar-merge.md) · Evidence: [EXP-021](../experiments/EXP-021-interference-filter.md)

## Why?
- With ADR-009, PFO is used more. External transmitters were producing straight 60–76 dBZ lines on the map.
- Hourly CSI 0.519 → 0.545; forecast FAR 0.323 → 0.295.
- There is no brightness threshold, so strong real rain is kept.

## Trade-offs
- Forecast CSI stayed the same; no change in Girne (Kyrenia).
- In saturated rays, a gap wider than 3 rays counts as "no observation".
- The calibration pairs were rebuilt with the filtered composite.

<details>
<summary>Details</summary>

### Filter steps
The filter is applied in polar space, before gridding, to both radars:
1. A ray with a saturated receiver is dropped; a gap of ≤ 3 rays is filled from both sides, and a wider one counts as "no observation" (the upper scan or LCA takes over), not as "dry".
2. A gate is deleted where the filtered value is 30 dB (10 dB next to a corrupted ray) above the raw signal.
3. A very strong single-ray gate with no counterpart on either side is deleted.

No brightness threshold is used: strong real rain is kept.

### Results
- Hourly CSI 0.519 → 0.545; forecast FAR 0.323 → 0.295, CSI the same. No change in Girne.
- The calibration pairs were rebuilt with the filtered composite (offset 13.56 dB; 13.31 without the filter).

### Rollback
1. `config.py`: `"rfi": False`
2. Rebuild the calibration pairs with this setting: [runbook, calibration after a composite change](../runbook.md#calibration-after-a-composite-change).
3. Restart the services:

```
systemctl --user restart cynowcast-run cynowcast-verify cynowcast-api
```

</details>
