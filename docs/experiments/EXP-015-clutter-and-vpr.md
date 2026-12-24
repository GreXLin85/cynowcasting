# EXP-015: Can false echoes be removed, and can VPR catch rain missed at long range?

> **Answer:** The new false-echo map (clutter v2) removes the sea echo west of Paphos with no loss of hits at stations; it went into operation. The speckle filter and VPR correction did not.
> Decision: [ADR-008](../decisions/ADR-008-clutter-and-vpr.md) · Code: `experiments/exp015_qc_vpr.py`, `experiments/exp015_score.py`

## What we tried

According to EXP-014, the radar analysis has a false-alarm rate of ~0.67 and a hit rate of ~0.55.
We tried three fixes: a new [clutter](../glossary.md) map (v2), removing small echo islands (speckle) and [VPR](../glossary.md) correction.
We compared each variant hourly with SYNOP, Netatmo and AWS observations over 544 composites.

![Before/after (12-11 08:27): the disc west of PFO is removed](fig/exp015_once_sonra.png)

## Result

Cells: hit/miss/false alarm · CSI.

| Variant | SYNOP all | SYNOP north | AWS (south, mountainous) | Decision |
|---|---|---|---|---|
| A operational (v1) | 56/43/113 · 0.264 | 47/40/96 · 0.257 | 99/123/123 · 0.287 | previous |
| **B clutter v2** | 56/43/114 · 0.263 | 47/40/96 · 0.257 | 99/123/124 · 0.286 | adopted |
| G v2 + light speckle | 54/45/104 · 0.266 | 45/42/88 · 0.257 | 99/123/116 · 0.293 | not adopted |
| E v2 + VPR | 55/44/133 · 0.237 | 46/41/112 · 0.231 | **121/101/147 · 0.328** | off |

Clutter v2 is neutral at stations but cleans ~9% of the echo area. VPR helps in the south and increases false alarms in the north.

## Limitations

- 4 days of data, 4 wet hours in Girne (Kyrenia). The Girne row is statistically weak.
- The clutter v2 map also covers the evaluation period (it does not use ground observations, only echo frequency).
- VPR v1 does not model beam broadening or the bright band separately.

<details>
<summary>Method and full results</summary>

### Files

- Scripts: `experiments/exp015_qc_vpr.py` (point extraction), `experiments/exp015_score.py` (scoring)
- Results: `experiments/results/exp015_points.npz`, `experiments/results/exp015.json`
- Decision: [ADR-008](../decisions/ADR-008-clutter-and-vpr.md)

### Question

According to EXP-014, the forecast is limited by the radar's current view. The radar analysis has a false-alarm rate of ~0.67 and a hit rate of ~0.55. We tested both sides of the problem:

1. **False echoes** (false alarms): can echoes that are not rain be removed?
2. **VPR**: where the beam passes high, can missed rain be caught with a vertical profile correction?

### Inspection findings

- **The sea echo west of Paphos.** This is the largest false echo in the composite.
  - A disc of about 2,000 pixels over the sea, 30–60 km west of PFO.
  - It appears only in the 0.5° scan; it is absent in the 1.4° scan.
  - Values 7–15 dBZ (median 9.6). Present every hour, stronger at night.
  - Sea echo that passes the Doppler filter, or anomalous propagation.
  - Figures: [fig/exp015_baf_deniz_yankisi.png](fig/exp015_baf_deniz_yankisi.png) (a grey-blue fan that stays in the same place in every frame), [fig/exp015_yanki_sikligi.png](fig/exp015_yanki_sikligi.png).
- **The existing static map did not catch it.** The static map (v1) masks only pixels with ≥15 dBZ and ≥50% frequency. This echo is weaker.
- **Small islands.** 64% of echo islands are 1–3 pixels.

### Methods

- **Clutter v2** (`qc/clutter.py: build_map_v2`): from every 4th volume of the last 7 days, build a ≥7 dBZ echo frequency map per radar and per scan. A pixel is masked in either of these two cases:
  - frequency ≥ 0.6, or
  - frequency ≥ 0.25 and the frequency in the next scan up is less than 0.4 times this (while the upper scan's beam is < 3 km).

  The mask is dilated by 2 pixels. The idea: real rain appears in stacked scans together. Sea and ground echo appear only in the low scan. The 3 km condition stops a beam that passes over the rain from counting as "absent above". The mask has 2,571 pixels for PFO scan0 and 107 for LCA.
- **Speckle** (`remove_speckle`): weak, small echo islands are removed from the composite. Strong version: ≤3 pixels and peak < 20 dBZ. Light version: 1 pixel and peak < 12 dBZ.
- **VPR** (`qc/vpr.py`):
  - In each composite, columns are selected: 5–60 km from the radar, lowest scan at ≤1.2 km height and ≥10 dBZ.
  - In these columns, the dB difference of the upper scans relative to the low scan is aggregated by median in 250 m bins. This is a conditional profile: only columns with echo in the upper scan too are counted.
  - At a distant pixel, −dZ(h) is added according to the height of the selected beam. No correction below 1 km. The correction is clipped to [−6, +10] dB.
  - Median profile: −5.6 dB at 2 km, −11.6 dB at 3 km, −14.7 dB at 4 km. A profile could be built in 342 of 544 frames.

### Verification

- Data: the whole archive, 544 composites (12-09 23:53 → 12-13 14:33).
- The radar analysis (current view) of each variant was compared hourly with ground observations. Criterion: is there raw R ≥ 0.1 mm/h rain within 2 km of the station?
  - SYNOP: 979 hours, 99 wet.
  - Netatmo: h1 > 0; 426 hours, 66 wet.
  - AWS: hourly total ≥ 0.2 mm; 1,075 hours, 222 wet.

Each cell has hit/miss/false alarm and CSI.

| Variant | SYNOP all | SYNOP north | Girne 17510 | Netatmo | AWS (south, mountainous) |
|---|---|---|---|---|---|
| A operational (v1) | 56/43/113 · 0.264 | 47/40/96 · 0.257 | 3/1/13 · 0.176 | 25/41/52 · 0.212 | 99/123/123 · 0.287 |
| **B clutter v2** | 56/43/114 · 0.263 | 47/40/96 · 0.257 | 3/1/13 · 0.176 | 25/41/52 · 0.212 | 99/123/124 · 0.286 |
| C v2 + speckle | — · 0.250 | — · 0.248 | 2/2/8 · 0.167 | — · 0.202* | — · 0.281* |
| G v2 + light speckle | 54/45/104 · 0.266 | 45/42/88 · 0.257 | 2/2/10 · 0.143 | 25/41/51 · 0.214 | 99/123/116 · 0.293 |
| E v2 + VPR | 55/44/133 · 0.237 | 46/41/112 · 0.231 | 2/2/14 · 0.111 | 27/39/57 · 0.220 | **121/101/147 · 0.328** |

(*) Row C is from the first run (Netatmo n=402, AWS n=1,024); the other rows are from the last run.

Mean echo area (≥7 dBZ):

| A | B | G | E |
|---|---|---|---|
| 4,994 pixels | 4,553 pixels (−9%) | 4,538 pixels | 5,568 pixels (+11%) |

#### VPR split by beam height (all sources, hit/miss/false alarm · CSI)

| Selected beam | A | E (VPR) |
|---|---|---|
| < 1.5 km | 56/11/178 · 0.229 | 55/12/182 · 0.221 |
| 1.5–2.5 km | 56/33/53 · 0.394 | 58/31/62 · 0.384 |
| > 2.5 km | 54/147/50 · 0.215 | 68/133/78 · 0.244 |
| > 2.5 km, SYNOP only | 6/20/16 | 7/19/27 |
| > 2.5 km, AWS only | 39/95/18 | 51/83/31 |

Before/after example (12-11 08:27): [fig/exp015_once_sonra.png](fig/exp015_once_sonra.png). The disc west of PFO is removed. At the outer edge of the disc, where frequency drops below 0.25, a thin, weak arc remains.

### Interpretation

- **Clutter v2 is neutral at stations and useful over the area.**
  - No station loses any hits.
  - The removed echo is over the sea, where there are no stations. It is ~9% of the frames' echo area.
  - This fixed disc pulls the motion field towards zero in STEPS and RainNet, and carries false rain towards Paphos–Troodos.
  - It went into operation.
- **Speckle reduces false alarms but also removes real light rain.** The strong version clearly lowers hits. The light version is neutral in CSI, but it misses one of Girne's 4 wet hours. Not adopted.
- **VPR depends on the region.**
  - At the southern mountainous AWS stations, where blockage makes the beam pass at > 2.5 km, hits go 39 → 51 and CSI 0.26 → 0.31.
  - In the north (SYNOP), false alarms go 96 → 112.
  - Physical explanation: on the windward slope of Troodos, rain grows in the low layer (seeder–feeder). So there is more rain near the ground than aloft. The Mesarya (Mesaoria) plain and Girne, however, are in a rain shadow; echo aloft evaporates as it falls.
  - The profile is built from columns near the radar (the south coast), so it corrects in the wrong direction for the north. It was kept off for the Girne-focused product.
- **Intensity.** VPR's effect on intensity could not be measured: AWS has 37–47 wet hours, and the log10(G/R) spread goes 0.59 → 0.58.

### All limitations

- 4 days of data, 4 wet hours in Girne. The Girne row is statistically weak.
- The clutter v2 map also covers the evaluation period (it does not use ground observations, only echo frequency).
- In a long, continuous week of rain, real rain could be masked if it reaches ≥ 0.6 frequency. Rule 2 is limited by the condition that the upper scan's beam is < 3 km.
- VPR v1 does not model beam broadening or the bright band separately.

### Next steps

- **Regional VPR:** only on the windward slope of Troodos, for beams raised by blockage.
- **Calibration:** the MFB offset (≈12.8 dB) is computed only from the southern mountainous AWS; at those stations the radar looks from high up. In the north, intensity may be overestimated. Regional calibration needs Netatmo and SYNOP to accumulate.
- Speckle and VPR will be retested once more rainy days accumulate.

</details>
