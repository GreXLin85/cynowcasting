# Documentation

The main [README](../README.md) explains what the project is. This page guides you to the other documents.

## What are you looking for?

| Question | Document | Type |
|---|---|---|
| How does the system work? | [Architecture](architecture.md) | Explanation |
| How do I install, start and stop it? | [Runbook](runbook.md) | How-to |
| Where are the radar files, and what format are they? | [Data sources](data-sources.md) | Reference |
| What does this term mean? | [Glossary](glossary.md) | Reference |
| Why was this method chosen? | The [decisions](#decisions) below | Explanation |
| What does the literature say? | [Research synthesis](../research/synthesis.md) | Explanation |
| How do we write the docs? | [Writing guide](writing-guide.md) | — |
| The project's first description | [Project brief v0.2](project-brief-v0.2.md) | History |

## Decisions

Each decision is one page: what was chosen, why, and what it costs. The evidence is in the linked experiment.

| # | Decision |
|---|---|
| [001](decisions/ADR-001-ingest-and-reading.md) | We read radar files with our own reader and collect them every minute. |
| [002](decisions/ADR-002-composite-and-qc.md) | We use a fixed clutter map; rain attenuation correction is off. |
| [003](decisions/ADR-003-nowcast-method.md) | Forecast method: STEPS ensemble on a 2 km grid, Lucas–Kanade for motion. |
| [004](decisions/ADR-004-point-events.md) | A point forecast comes not from a single pixel but from a neighbourhood that grows with lead time. |
| [005](decisions/ADR-005-calibration.md) | Radar intensity is corrected against ground stations with a single offset. |
| [006](decisions/ADR-006-interface.md) | Interface: one screen, one sentence, a 60-minute bar chart. |
| [007](decisions/ADR-007-rainnet-blend.md) | The probability comes from a blend of STEPS and the pre-trained RainNet model. |
| [008](decisions/ADR-008-clutter-and-vpr.md) | A daily-refreshed clutter map is on; VPR correction is off. |
| [009](decisions/ADR-009-two-radar-merge.md) | The two radars are merged by taking the larger value at each pixel; Paphos joins only with low beams. |
| [010](decisions/ADR-010-interference-filter.md) | Interference from an outside transmitter at the Paphos radar is removed by comparing with the raw signal. |

## Experiments

Each experiment answers one question. The answer is at the top; the method and full results are below.

**Used in the live system:**

| # | Question |
|---|---|
| [001](experiments/EXP-001-readers.md) | Which reader reads the radar files fastest and most correctly? |
| [002/004](experiments/EXP-002-004-calibration.md) | How consistent are the two radars with each other and with ground stations? |
| [003](experiments/EXP-003-blockage-and-composite.md) | Which radar beams do the mountains block over Girne (Kyrenia)? |
| [005/006/009](experiments/EXP-005-006-009-motion-method-cross.md) | Which motion and forecast method is best? |
| [007](experiments/EXP-007-ml.md) | Is machine learning useful on a machine without a GPU? |
| [008](experiments/EXP-008-point-events.md) | What neighbourhood and threshold should the point forecast use? |
| [010](experiments/EXP-010-rainnet-blend.md) | Does blending STEPS with RainNet improve the forecast? |
| [014](experiments/EXP-014-ground-verification.md) | How well do the forecasts match ground observations? |
| [015](experiments/EXP-015-clutter-and-vpr.md) | Do the clutter filter and VPR correction help? |
| [016](experiments/EXP-016-regional-intensity-calibration.md) | Do the north and south need separate intensity corrections? |
| [018](experiments/EXP-018-bot-alert-logic.md) | How would the Telegram alert rules have behaved on logged forecasts? |
| [020](experiments/EXP-020-per-radar-tuning.md) | How should the two radars be merged? |
| [021](experiments/EXP-021-interference-filter.md) | How do we clean the interference at the Paphos radar? |

**Tried and dropped:**

| # | Question | Why it was dropped |
|---|---|---|
| [011](experiments/EXP-011-mtg-satellite.md) | Do a satellite cloud mask and lightning data help? | No benefit in winter |
| [013](experiments/EXP-013-nwp-features.md) | Should weather model forecasts be added to the blend? | No benefit on 3 days of data; model rainfall is harmful |
| [017](experiments/EXP-017-h40b-satellite-rain.md) | Can a satellite rainfall product replace the radar? | Far behind the radar (CSI 0.08 vs 0.27) |
| [019](experiments/EXP-019-polarimetry.md) | Do polarimetric channels improve intensity? | ZDR is broken, KDP is noisy; no benefit for Girne |

The scripts are under `experiments/` and the small result files under `experiments/results/`.
