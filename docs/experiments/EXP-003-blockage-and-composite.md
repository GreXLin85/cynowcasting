# EXP-003: Which radar sees Girne (Kyrenia), and with which beam?

> **Answer:** The Beşparmak (Kyrenia) range cuts the lowest beam of both radars. The lowest clear beam that represents Girne is **LCA 1.36° (~1.4 km)**.
> Decision: [ADR-002](../decisions/ADR-002-composite-and-qc.md) · Code: `experiments/exp003_blockage_map.py`, `experiments/exp_main.py comp`

## What we tried

Using the Copernicus GLO-90 elevation model ([DEM](../glossary.md)), we traced the beams of both radars to Girne. For each beam we computed the share blocked by mountains (CBB; 0 clear, 1 fully blocked). The method is Bech (2003), with the 4/3 Earth assumption. We also tested with a backtest which composite method suits the forecast.

## Result: the first beam that sees Girne clearly is LCA 1.36°

| Radar → Girne | 0.5° | 1.36° | 2.22° | 3.08° |
|---|---|---|---|---|
| LCA (50 km, az 333°) | h=684 m, **CBB 1.0** | h=1437 m, CBB 0.20 ✓ | h=2186 m, 0.0 | h=2942 m, 0.0 |
| PFO (94 km, az 48°) | h=1737 m, **CBB 1.0** | h=3156 m, **CBB 1.0** | h=4568 m, 0.0 ✓ | h=5993 m, 0.0 |

![CBB map](fig/exp003_cbb.png)

## Limitations

- The near range (<2 km) is excluded: here the DEM appeared higher than the antenna.
- The composite table measures how predictable a variant is, not how accurate it is.

<details>
<summary>Method and full results</summary>

### Questions

Which radar sees Girne, and with which beam? Which composite method is best for the forecast?

### a) Blockage from the DEM (Bech 2003, Copernicus GLO-90, 4/3 Earth)

- The Beşparmak (Pentadaktylos) range cuts the lowest beam of both radars. The lowest clear beam that represents Girne is **LCA 1.36° (~1.4 km)**.
- In the near range (<2 km) the DEM appeared higher than the antenna and made CBB 1 everywhere. So the near range was excluded.
- Observed share within the 512² area: lowest/quality **0.632**, max **0.669**.
- Static clutter (echo frequency in the archive > 50% and > 15 dBZ): 4 pixels in LCA scan0, 113 pixels in PFO scan0.

### b) Forecast skill of the composite/QC variants

Details and table: [EXP-006/009 results](EXP-005-006-009-motion-method-cross.md#composite-variants). Each variant was scored against its own composite, so the "truth" also changes. The table measures a variant's **predictability**, not its accuracy.

</details>
