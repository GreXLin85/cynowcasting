# Research synthesis: what we know, what we chose, and why

> A one-page summary of the [research cards](README.md). Each point links to the card it rests on. The numerical evidence for decisions that depend on experiments is in the ADRs under `docs/decisions/`.

## In short

- **The data drives the design.** The calibration of the two X-band radars is 9–20 dB low. So we apply a single-number correction against rain gauges ([MFB](../docs/glossary.md)).
- **The mountains cut off Girne (Kyrenia).** The Beşparmak (Kyrenia) range blocks the lowest beams. The Larnaca radar's 1.36° beam sees Girne best.
- **Skill is short-lived.** Beyond 20 min, the forecast should be shown as a probability. The method is STEPS + LK; the choice of motion method makes little difference.
- **Training a deep model is not realistic.** There is no Cyprus radar archive, and the hardware is CPU only. A ready-made RainNet is used in a blend with STEPS.
- **The interface is one sentence + a 60 min bar chart.** "No data" never looks like "no rain".

## 1. Data: the part that shapes the design most

- The files are [GAMIC HDF5](../docs/glossary.md), not standard ODIM. We wrote our own reader (bit-identical to xradar, 7.7× faster).
- Both radars are X-band. The signal weakens strongly in rain; distant cells look weak.
- The calibration changes from period to period. A fixed Z-R and absolute thresholds are unreliable.
- No radar archive for Cyprus exists anywhere. There are no minute-level ground measurements in Girne either.

<details>
<summary>Data findings and sources</summary>

| Finding | Result | Source |
|---|---|---|
| Files are **GAMIC HDF5** (not ODIM), 8 elevations, 100 m gates, **no RHOHV**, 8-bit PHIDP | Our own h5py reader (bit-identical to xradar, 7.7× faster) | [gamic-hdf5](datasets/gamic-hdf5.md), EXP-001 |
| Both radars are **X-band** (3.28 cm) | Strong attenuation in rain → PHIDP correction needed; distant cells and cells behind others look weak | [cyprus-dom-radars](datasets/cyprus-dom-radars.md), [diederich-2015](papers/diederich-2015-specific-attenuation.md), [matrosov-2005](papers/matrosov-2005-xband-qpe.md) |
| Calibration is **9–20 dB low** compared with GPM and varies by period | Fixed Z-R + absolute thresholds are unreliable → **mean field bias (MFB)** correction against AWS | [loulli-2024](papers/loulli-2024-cyprus-radar-calibration.md), [loulli-2025-xband-gpm](papers/loulli-2025-xband-gpm-calibration.md), EXP-004 |
| LCA timestamps are shifted by +2 hours | Time = file name | [docs/data-sources.md](../docs/data-sources.md) |
| Agromet keeps only 2.5 hours; **WIS2/NOAA S3 keeps ~61 hours** | Continuous collector + S3 backfill; delete raw files, keep the downsampled ones | [wis2-global-cache](datasets/wis2-global-cache.md) |
| 10 min rainfall at 53 AWS stations (latest window only) | The collector saves it → ground truth for calibration and verification | [cyprus-dom-aws](datasets/cyprus-dom-aws.md) |
| No minute-level ground measurements in Girne (nearest AWS ~20 km to the south; SYNOP 17510 is hourly) | Onset-time verification **against the radar itself** (pixel level); later a local sensor/ESP32 | [kktc-meteor](datasets/kktc-meteor.md), [ogimet-synop](datasets/ogimet-synop.md) |
| A radar archive for Cyprus **exists nowhere**; OPERA does not cover Cyprus | Until enough local data builds up for model training, ML stays at the calibration/inference level | [opera](datasets/opera.md), [gpm-imerg](datasets/gpm-imerg.md) |

</details>

## 2. Girne's geography

- The Beşparmak range blocks the 0.5° beam of both radars ([blockage](../docs/glossary.md)).
- The lowest clean beam that represents Girne is LCA 1.36° (~1.4 km). PFO only gets there at 2.22° (~4.6 km).
- In winter the melting level is low. The LCA beam sometimes touches the bright band, and the PFO beams are in snow.
- Whether a place is on the windward or leeward side of the mountains changes predictability by ~2×.

<details>
<summary>Geography details and sources</summary>

- The Beşparmak range blocks the 0.5° beam of both radars. The lowest clean beam that represents Girne is **LCA 1.36° (~1.4 km)**; PFO only gets there at 2.22° (~4.6 km). → The composite uses the "lowest usable beam" (not a pseudo-CAPPI). The first decision gave LCA priority; later we moved to merging the two radars ([ADR-009](../docs/decisions/ADR-009-two-radar-merge.md)). [bech-2003](papers/bech-2003-beam-blockage.md), [germann-2022](papers/germann-2022-radar-complex-orography.md), EXP-003.
- In winter the median melting level is ~2.2 km (p10 1.5 km) → LCA 1.36° sometimes touches the bright band; the PFO beams are in snow. VPR correction is out of scope; the quality score has a height penalty. [kitchen-1994](papers/kitchen-1994-vpr-bright-band.md).
- Whether a place is on the windward or leeward side of the mountains changes predictability by ~2× (in northerly flow, Girne is windward). [foresti-2014](papers/foresti-2014-orography-predictability.md), [mandapaka-2012](papers/mandapaka-2012-alpine-orography.md).

</details>

## 3. Forecast method

- The expected skill is short-lived. At 60 min, CSI for light rain is ≈ 0.25; beyond 20 min the forecast should be shown as a probability.
- The choice of motion (optical flow) method makes little difference (<2%). The scale filter and growth/decay matter more.
- A point forecast is not taken from a single pixel. The neighborhood radius grows with lead time.

<details>
<summary>Method details and sources</summary>

- **Expected skill is short-lived:** convective features lose correlation after ~20 min, and 1-hour events after ~25 min; at 60 min, light rain CSI ≈ 0.25. → Beyond 20 min the forecast should be shown as a **probability**. [germann-2002](papers/germann-2002-scale-predictability.md), [ruzanski-2012](papers/ruzanski-2012-xband-predictability.md), [imhoff-2020](papers/imhoff-2020-nowcast-evaluation.md), [ebert-2004](papers/ebert-2004-sydney-fdp-verification.md).
- **The choice of optical flow makes little difference** (<2%); the scale filter and growth/decay matter more. Tested: LK, VET, DARTS, Proesmans × persistence, extrapolation, S-PROG, ANVIL, STEPS, LINDA. [ayzel-2019](papers/ayzel-2019-rainymotion.md), [pulkkinen-2019](papers/pulkkinen-2019-pysteps.md), [pulkkinen-2020-anvil](papers/pulkkinen-2020-anvil.md), [pulkkinen-2021-linda](papers/pulkkinen-2021-linda.md), [seed-2003](papers/seed-2003-sprog.md), [bowler-2006](papers/bowler-2006-steps.md). → Result: EXP-005/006, ADR-003.
- **A point forecast is not taken from a single pixel:** the neighborhood radius grows with lead time (optimal scale growth is ~1 km/min; we start more conservatively). [germann-2004](papers/germann-2004-probability-forecasts.md). → EXP-008.
- pysteps 2.1 now has an **xarray interface**; defaults are ar_order=2, n_cascade_levels=6, CDF probability matching. [pysteps](libraries/pysteps.md).

</details>

## 4. Machine learning (CPU only, no archive)

- Deep models that need training (DGMR, NowcastNet, diffusion) are not realistic with this hardware and data.
- First comes calibrating the point probability from the ensemble.
- Then running pre-trained models (RainNet, DGMR UK); once data builds up, a small CNN.

<details>
<summary>ML details and sources</summary>

- Deep models that need training (DGMR, NowcastNet, Earthformer, diffusion) are **not realistic** with this hardware/data. [ravuri-2021](papers/ravuri-2021-dgmr.md), [zhang-2023](papers/zhang-2023-nowcastnet.md), [gao-2023-prediff](papers/gao-2023-prediff.md).
- Feasible order:
  1. ensemble → point **probability calibration** (logistic/LightGBM, per threshold + lead time) [kurki-2025](papers/kurki-2025-probability-calibration.md);
  2. inference with the pre-trained **RainNet** (Zenodo 3630429, ~11 s per 60 min on CPU) [rainnet](libraries/rainnet.md);
  3. DGMR UK (TF, ~19 s per member) [dgmr-tfhub](libraries/dgmr-tfhub.md);
  4. once data builds up, a small growth/decay CNN (the L-CNN idea) [ritvanen-2023](papers/ritvanen-2023-lcnn.md).
- → EXP-007.

</details>

## 5. Interface (one screen)

- Pattern: one sentence + a 60 min bar chart. Bands are light/moderate/heavy, not mm/h.
- Uncertainty is written in the text as a range, e.g. "10–20 dk" ("10–20 min"). Ranges in charts are often misread.
- "No data" never looks like "no rain"; the data age is always visible.

<details>
<summary>Interface details and sources</summary>

- Pattern: **one sentence + a 60 min bar chart** (bands: light/moderate/heavy, not mm/h). [next-hour-precip-patterns](ux/next-hour-precip-patterns.md)
- Uncertainty as a **range** in the text ("10–20 dk"). Ranges in charts are often misread (36%). [uncertainty-communication](ux/uncertainty-communication.md)
- **"No data" never looks like "no rain"**; the data age is always visible. [microcopy-tr](ux/microcopy-tr.md), [yr-nowcast](projects/yr-met-norway-nowcast.md)
- Blue is for rain only; a colorblind-safe 4-step blue ramp; light/dark theme. [precip-color-palettes](ux/precip-color-palettes.md)
- Map: MapLibre + OpenFreeMap positron, secondary (collapsible). [basemap-maplibre](ux/basemap-maplibre.md)
- Rule set: progressive disclosure, 4/8 spacing scale, max. 480 px width. [minimal-ui-principles](ux/minimal-ui-principles.md)

</details>

## 6. Open risks

- Intensity classes stay uncertain until enough rainy AWS samples build up. Rain/no-rain detection is more robust.
- The radar sees ~half of the hours in which a station reports rain (POD 0.54, EXP-014).
- The evaluation data has no seasonality and no summer convection.

<details>
<summary>All open risks</summary>

1. Calibration offset: the MFB is updated as rainy AWS samples build up. Until then, intensity classes are uncertain (rain/no-rain detection is more robust).
2. Systems arriving from the north (from the sea): the area north of Girne is seen by LCA's 1.36°+ beam. As range and height increase, low-level rain can be missed.
3. Ground truth (EXP-014): the radar sees ~half of the hours in which SYNOP stations report rain (POD 0.54). Misses concentrate in the northwest (Güzelyurt (Morphou)/Lefke (Lefka)) and the Karpaz (Karpas) peninsula. The 1-hour forecast BSS is 0.12, and the blend beats pure STEPS.
4. Evaluation data: only the days we collected. No seasonality and no convective summer events (the radars are off in summer).

</details>

## 7. R&D outcome: choices confirmed by experiments

- Two findings from the literature were confirmed on local data: "motion choice is secondary" (ayzel-2019) and "calibration is 9–20 dB low" (loulli-2024/2025).
- The method is STEPS + LK, 2 km, 20 members. A blend with a ready-made RainNet improved the point probability.
- The MTG satellite cloud mask turned out to be unsuitable for QC.

<details>
<summary>Choice and evidence per topic</summary>

| Topic | Choice | Evidence |
|---|---|---|
| Composite | First decision: LCA first, PFO only in gaps; attenuation correction off | [ADR-002](../docs/decisions/ADR-002-composite-and-qc.md): compared with "lowest", CSI 0.31 → 0.49, FAR 0.62 → 0.30 |
| Composite (final form) | Merge of the two radars, `union3500`: the larger value per pixel, PFO beam ≤ 3.5 km; PFO interference filter | [ADR-009](../docs/decisions/ADR-009-two-radar-merge.md): forecast CSI 0.155 → 0.230; [ADR-010](../docs/decisions/ADR-010-interference-filter.md) |
| Calibration | Robust MFB, ~12.5 dB (consistent with the literature), applied to intensity only | [ADR-005](../docs/decisions/ADR-005-calibration.md) |
| Method | STEPS + LK, 2 km, 20 members | [ADR-003](../docs/decisions/ADR-003-nowcast-method.md): best Brier, skill close to 1 km, ~30× cheaper |
| ML | Ready-made RainNet (DWD) in a logistic blend with STEPS; for point probability BSS +14%…+87%, "başlıyor" ("starting") false alarms 0.36 → 0.23. Data for local training is still not enough | [EXP-007](../docs/experiments/EXP-007-ml.md), [EXP-010](../docs/experiments/EXP-010-rainnet-blend.md), [ADR-007](../docs/decisions/ADR-007-rainnet-blend.md) |
| Satellite (MTG) | The cloud mask is not suitable for QC (it misses low clouds at night, and stations confirm echoes it calls "clear"); lightning data is being collected | [EXP-011](../docs/experiments/EXP-011-mtg-satellite.md) |
| Point wording | P ≥ 0.5 "başlıyor" ("starting"), 0.2–0.5 "olabilir %X" ("possible, X%"), ranges cover 94–98% | [ADR-004](../docs/decisions/ADR-004-point-events.md) |

</details>
