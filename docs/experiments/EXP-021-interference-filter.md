# EXP-021: Can external transmitter (RF) interference on the Paphos radar be filtered out?

> **Answer:** Yes. The filter cut the ≥ 50 dBZ pixels on the map from 50,583 to 145; at the gauges, CSI went 0.519 → 0.545. It went live.
> Decision: [ADR-010](../decisions/ADR-010-interference-filter.md) · Code: `engine/src/cynowcast/qc/interference.py`

## What we tried

The map shows straight 60–76 dBZ lines coming out of Paphos (PFO); LCA has none.
Another transmitter saturates the receiver. We wrote a filter that finds corrupted rays by their signature (Zh − UZh difference, a ray above noise).
We chose the thresholds from radar statistics only. Then we tested on the map, at the gauges and in the 60 min forecast.

![before/after](../../experiments/results/exp021_harita.png)

## Result

Hourly gauge comparison: 7,208 station-hours, 1,238 wet.

| | POD | FAR | CSI | False rain in dry hours |
|---|---|---|---|---|
| Unfiltered | 0.816 | 0.411 | 0.519 | 0.31 mm/h |
| **Filtered** | 0.808 | 0.373 | **0.545** (Δ +0.006…+0.052) | **0.11 mm/h** |

In the 60 min forecast, CSI did not change (0.230), and false alarms dropped. No difference in Girne (Kyrenia).

## Limitations

- A single week. If the interference changes shape (e.g. weaker, short range), the thresholds may not be enough; a few single points remain.
- The `clutter_v2` map and the RainNet blend coefficients, both made while the filter was off, were not renewed.
- The gauges are on land; the clean-up over the sea was confirmed only from the map and the signature tests.

<details>
<summary>Method and full results</summary>

**Decision:** [ADR-010](../decisions/ADR-010-interference-filter.md) · **Code:** `engine/src/cynowcast/qc/interference.py`
**Scripts:** `exp021_stats.py` (signature) → `exp021_frames.py` (on/off composite) → `exp021_score.py` (gauges); forecast: `modal_app.py::rfi` → `exp021_fcscore.py`
**Data:** 1055 frames (9–16 December), 2114 volumes.

### 1. What do we see?

The map shows straight 60–76 dBZ lines coming out of Paphos (PFO). Their direction and elevation are random from scan to scan; they appear at every hour of the day. LCA has none.

- **Corrupted ray:** another transmitter saturates the receiver. Unfiltered reflectivity (UZh) is ~60 dB above noise over the whole range, with a constant SNR of ~53 dB (Z ∝ r²).
- **±1 ray:** the processor leaks the corrupted ray's values into its neighbours. That is why the lines come in pairs 2 rays apart. There, Zh is 60–70 dBZ while UZh is at noise level.
- The source (e.g. another radar, a wireless network) was not identified.

### 2. Signature tests

| Test | LCA (clean control) | PFO |
|---|---|---|
| Zh − UZh > 1 dB at a rainy gate | **0** in 78 million | 6.9% |
| Zh − UZh > 10 dB | 0 | 1.8% |
| More than half of the far gates above noise + 20 dB (ray) | **0** in 1.9 million | 20,669 |

- Medium differences (1–30 dB) are mostly not interference. In rain, the processor fills a filtered gate from the neighbouring ray.
- So 10–30 dB is removed only next to a corrupted ray.
- The thresholds were chosen from these statistics; ground gauges were not used in the selection.
- False positives: 0 LCA rays dropped across the whole archive. With an artificial +9 dB added to 120 LCA volumes (PFO sensitivity), 6 in ~217 thousand rays.

### 3. Map

| ≥ 50 dBZ pixels | Unfiltered | Filtered |
|---|---|---|
| Whole area | 50,583 | 145 |
| Around the island | 1,162 | 20 |
| Frames with ≥ 30 such pixels | 129 | 0 |

The total ≥ 7 dBZ area dropped by only 3.4%. But in 8 frames on 16 December 21:52–22:58 UTC, 66–78% of the echo was interference.

### 4. Hourly gauge comparison: details

- Of the 120 hours whose detection was switched off, 110 were dry and 10 were wet.
- All 10 of those hours are in Troodos (0.2–0.8 mm). The echo jumps in a single frame and disappears; most likely a chance interference hit.
- The highest radar rain seen in an hour at the gauges went 188 → 25 mm/h.
- Northern stations and Girne: no difference at all (frames changed in Girne: 0/1055). The PFO beam is above 3.5 km there, so LCA is used.

### 5. 60 min forecast (the same 312 cases as EXP-020, test half)

| | POD | FAR | CSI | Brier |
|---|---|---|---|---|
| Unfiltered | 0.258 | 0.323 | 0.230 | 0.143 |
| Filtered | 0.254 | 0.295 | 0.230 (Δ −0.002…+0.004) | 0.142 |

False alarms go down; overall hits do not change. Girne is the same (POD 0.46, FAR 0.11). Modal cost $0.48.

</details>
