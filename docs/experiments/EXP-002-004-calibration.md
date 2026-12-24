# EXP-002/004: Does attenuation correction help, and how far is radar rain off from the ground?

> **Answer:** Attenuation correction makes the difference between the two radars larger, so it is off. Radar rain is ~12–14 dB (~6–8 times in amount) lower than ground measurements; we correct this with a median MFB offset.
> Decision: [ADR-002](../decisions/ADR-002-composite-and-qc.md) (attenuation), [ADR-005](../decisions/ADR-005-calibration.md) (calibration) · Code: `experiments/exp002_004_calibration.py`, `engine/src/cynowcast/calibration.py`

## What we tried

We measured how differently the two radars (LCA and PFO) see the same pixel in the overlap area. We did this with [X-band](../glossary.md) attenuation correction on and off. Then we compared radar rain with the 10-minute rainfall of the [AWS](../glossary.md) stations in the south.

## Result: the radar reads ~12–14 dB low, and the correction makes the difference larger

| Comparison | Sample | Median difference | Use |
|---|---|---|---|
| LCA − PFO, attenuation correction off | 167 pixels | −0.88 dB (IQR −5.5 … +3.4) | default |
| LCA − PFO, correction on (PHIDP, α = 0.28 dB/°) | 365 pixels | +2.52 dB (IQR −4.9 … +9.2) | off |
| AWS / radar, all stations | 27 wet pairs | **13.6 dB** | – |
| AWS / radar, station ≤ 800 m | 18 wet pairs | **12.5 dB** | [MFB](../glossary.md) uses this limit |

## Limitations

- The radar–radar comparison rests only on the last 30 pairs (first day).
- There are no ground measurements in Girne (Kyrenia). The offset is generalised from southern stations.
- It is not yet known whether the offset changes with season or rain type.

<details>
<summary>Method and full results</summary>

### Files

- Questions: Does X-band attenuation correction improve consistency? How biased is radar rain relative to ground measurements?
- Scripts: `experiments/exp002_004_calibration.py` (radar–radar + first AWS scan), `engine/src/cynowcast/calibration.py` (continuous MFB)
- Raw results: `experiments/results/exp002_004.json`, `data/cache/gauge_pairs.jsonl`, `data/cache/calibration.json`
- Decisions: [ADR-002](../decisions/ADR-002-composite-and-qc.md) (attenuation), [ADR-005](../decisions/ADR-005-calibration.md) (calibration)

### a) LCA − PFO difference (overlap area, both radars > 15 dBZ, beam height difference < 1 km, CBB < 0.3)

| Attenuation correction | n pixels | median (dB) | IQR (dB) |
|---|---|---|---|
| off | 167 | −0.88 | −5.5 … +3.4 |
| on (PHIDP, α = 0.28 dB/°) | 365 | +2.52 | −4.9 … +9.2 |

- With the correction on, the number of overlapping wet pixels rises; but the difference grows and the spread widens. PHIDP is 8-bit and noisy, and there is no RHOHV, so the correction adds a one-sided error.
- **Result:** attenuation correction is off by default. Its effect on forecast skill is in the `comp:atten` row (EXP-005-006-009).
- Limitation: only the last 30 pairs were used (first day). It should be run again as the archive grows:

  ```bash
  uv run python ../experiments/exp002_004_calibration.py 300
  ```

### b) Radar against AWS (10 min total, 3×3 km around the station, Z = 200R^1.6, offset 0)

The measurement comes from 14 windows collected between 14:00 and 16:35 UTC on 2026-12-12 (a rainy afternoon in the south).

| Sample | wet pairs (G ≥ 0.2 mm/10 min, R > 0) | median 16·log10(G/R) | with ΣG/ΣR |
|---|---|---|---|
| all stations | 27 | **13.6 dB** | 14.9 dB |
| ≤ 800 m | 18 | **12.5 dB** | 13.5 dB |
| ≤ 600 m | 16 | 12.5 dB | 13.7 dB |
| ≤ 400 m | 7 | 12.0 dB | 12.7 dB |

Per station (G ≥ 0.2): Kourris dam 12.3 dB · Farmakas (839 m) 16.6 dB · **Agros (1008 m) 37 dB** · **Polystypos (1067 m) 30 dB** · Saittas 9.6 dB · Tamassos 11.5 dB.

- Radar rain reads **~12–14 dB low**, that is ~6–8 times less in amount. This agrees with the 9–20 dB in the GPM comparison by Loulli et al. (2024, 2025).
- The high stations in the Troodos give an excessive offset because of blockage and orographic enhancement (seeder–feeder). So the **median** is used, and station height is limited to ≤ 800 m.
- Detection with the raw ≥ 7 dBZ mask: 66–82% of wet station windows are caught. In 67% of the windows where radar > 0, the rain gauge shows 0; since the gauge resolution is 0.1 mm, this is expected in light rain.
- The Z-R choice (200/1.6, 300/1.4, 250/1.2) is secondary next to such a large bias; the MFB offset absorbs the difference anyway.

### Open questions

- Does the offset change with season and rain type? The window is 72 hours, so the change will be monitored.
- There are no measurements in Girne. The offset is generalised from southern stations (same LCA radar, similar range).

</details>
