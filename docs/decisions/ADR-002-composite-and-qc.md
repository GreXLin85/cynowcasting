# ADR-002: LCA first in the composite, attenuation correction off

> **Decision:** In the composite we use LCA first; PFO only fills the gaps. Attenuation correction is off.
>
> **Status:** accepted; partly superseded by [ADR-009](ADR-009-two-radar-merge.md) (composite choice); the fixed clutter map moved to v2 with [ADR-008](ADR-008-clutter-and-vpr.md) · Evidence: [EXP-003](../experiments/EXP-003-blockage-and-composite.md), [EXP-002/004](../experiments/EXP-002-004-calibration.md)

## Why?
- LCA sees Girne (Kyrenia) lowest: its beam is at ~1.4 km. PFO sees the same place at ~4.6 km.
- Switching pixels between radars creates artefacts. 9 min CSI(0.1): LCA first 0.493, "lowest" 0.314.
- Attenuation correction raised the wet MAE around Girne from 0.9 to 7.5 mm/h.

## Trade-offs
- Western Cyprus is seen by LCA's high (~4–5 km) beam. Shallow rain can be missed there.
- QC for PFO (anaprop, sea clutter) is still open work.
- The relative calibration difference between PFO and LCA must be measured again as the archive grows.

<details>
<summary>Details</summary>

**History:** The first decision was "lowest"; EXP-003b changed it to "LCA first". The composite choice later changed again with [ADR-009](ADR-009-two-radar-merge.md).

**Sources:** [bech-2003](../../research/papers/bech-2003-beam-blockage.md), [germann-2022](../../research/papers/germann-2022-radar-complex-orography.md), [diederich-2015](../../research/papers/diederich-2015-specific-attenuation.md)

### Context
- LCA sees Girne lowest: its 1.36° beam is at ~1.4 km height. PFO sees the same place only with 2.22°, at ~4.6 km.
- The median difference between the two radars is −0.9 dB, but the IQR is −5.5…+3.4 dB, so the spread is wide.
- At night PFO produces hundreds of > 40 dBZ pixels over the far south-western sea; most likely anomalous propagation (ducting).

### Options and evidence
10 cases, extrap/LK @2km. Scored pixels: Girne ≤ 100 km ∩ seen by LCA ∩ both forecasts valid; the truth is the same (paired, `experiments/exp003b_paired.py`).

| Composite | CSI(0.1) 9 / 28 / 56 min | FAR(0.1) 9 min | FSS 9 min | false onset |
|---|---|---|---|---|
| LCA only | **0.530 / 0.335 / 0.222** | **0.27** | 0.90 | **0.029** |
| **LCA first** (PFO only where LCA does not see) | 0.493 / 0.310 / 0.199 | 0.30 | 0.89 | 0.031 |
| lowest (lowest beam per pixel) | 0.314 / 0.218 / 0.157* | 0.62* | 0.59* | 0.092* |

\* In the lowest variant and the "lowest if the LCA beam is > 2.5 km" variant, some pixels take their input from PFO but their truth from LCA. So these rows partly reflect a measurement mismatch, but the direction is consistent: switching pixels between radars creates artefacts.

Other observations (each variant against its own composite, `exp_main.json` `comp*`):
- **max**: increases coverage but raises MAE ~3×; clutter and anaprop pass straight through.
- **quality-weighted**: worse than lowest.
- **attenuation correction (atten)**: wet MAE around Girne 0.9 → 7.5 mm/h. PIA grows too large because PHIDP is 8-bit and noisy, and there is no RHOHV. It stays off.

### Decision details
- `ENGINE["composite"] = "priority"`: if LCA observes (CBB < 0.5, h < 5 km), LCA is used. PFO only fills the gaps; in practice the west (Paphos, Polis) and the south-western sea.
- The static clutter map is on. Attenuation correction is off.
- The API returns the radar that sees the point and the beam height (`radar_view`). If the beam is above 3 km, confidence drops one level and the line "Radar bu noktayı yüksekten görüyor" ("The radar sees this point from high up") is added below.

### Consequences and open work
- Western Cyprus is seen by LCA's high (~4–5 km) beam; shallow rain can be missed there. A better solution needs QC for PFO (a filter for anaprop and sea clutter, e.g. texture/TDBZ). After that, the "PFO if the LCA beam is > X km" rule should be tested again against a consistent truth.
- The relative calibration difference between PFO and LCA must be measured again as the archive grows (EXP-002).

</details>
