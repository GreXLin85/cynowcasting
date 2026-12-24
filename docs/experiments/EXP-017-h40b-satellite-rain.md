# EXP-017: Does H SAF H40B satellite rain catch what the radar misses?

> **Answer:** No. Of the 742 wet hours the radar misses, the satellite sees only 8. The product is not used.
> Decision: not used (no ADR) · Code: `experiments/exp017_h40b.py`

## What we tried

H SAF H40B blends MTG FCI infrared and microwave data; it arrives every 10 min with ~17 min latency.
We scored 357 images from 13 Dec 21:30 → 16 Dec 09:00 UTC at the same station-hours as the radar.

## Result

| | Detected | False alarm | CSI |
|---|---|---|---|
| Satellite ≥ 0.05 mm/h | 10% | 71% | 0.08 |
| Satellite ≥ 0.2 mm/h | 4% | 62% | 0.04 |
| Radar (raw ≥ 0.02) | 31% | 33% | 0.27 |
| Radar OR satellite ≥ 0.2 | 31% | 40% | 0.26 |

Adding the satellite does not raise hits; it only raises false alarms.

## Limitations

- A single winter period. It could be revisited in summer convection.
- The samples are dependent across stations and hours; no confidence interval was computed.
- The radar threshold was not tuned separately.

<details>
<summary>Method and full results</summary>

**Script:** `experiments/exp017_h40b.py` · **Result:** `experiments/results/exp017.json`

- Product: MTG FCI infrared + microwave blend, 10 min, latency ~17 min (EO:EUM:DAT:1086).
- Period: 13 Dec 21:30 → 16 Dec 09:00 UTC, 357 images.
- The same 4,930 station-hours (1,070 wet, G ≥ 0.1 mm) were scored together with the radar.
- Of the 742 wet hours the radar misses, the satellite sees only 8.
- Geolocation was checked: correlation with the radar is 0.35 with no shift, 0.37 at the best shift (8 km). With reversed orientations, 0.16 and 0.00.
- **Decision:** not used. A single winter period; it could be revisited in summer convection.
- Limitation: the samples are dependent across stations and hours; no confidence interval was computed. The radar threshold was not tuned separately.

</details>
