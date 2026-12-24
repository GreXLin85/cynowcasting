# EXP-011: Does MTG satellite data help radar quality control and the forecast?

> **Answer:** Not with this winter data. As hard QC, the cloud mask deletes real rain, and as a blend feature it adds nothing (EXP-012). It did not go into operation; data collection continues.
> Decision: not put into operation (no ADR) · Code: `experiments/exp011_satellite_qc.py`, `experiments/exp012_satellite_features.py`

## What we tried

We mapped the [MTG](../glossary.md) cloud mask and lightning (LI) data onto the radar grid for 3 days. We used AWS stations to test whether radar echoes are false where the mask says "clear". We checked how well lightning agrees with the radar. In EXP-012, we added both datasets to the blend as soft features.

## Result: "clear sky" echoes are real rain too

In 10 min windows where the radar sees rain at a station, the fraction in which the station also measures rain:

| Satellite mask (5×5 km) | n | Station wet fraction |
|---|---|---|
| clear | 42 | **0.548** |
| cloudy | 68 | 0.441 |
| mixed | 89 | 0.416 |

![Radar echoes in clear sky](fig/exp011_clear_sky_echo.png)

Using the mask as hard QC would have deleted real rain as well. The cloud and lightning features added to the blend did not change BSS (the difference is at noise level).

## Limitations

- Only 3 days of winter data; no summer convection.
- Lightning has no parallax correction, and the LI false-detection rate is unknown.
- At night the mask works with IR only; it seems to miss low/warm rain clouds.

<details>
<summary>Method and full results</summary>

### Questions and files

- Questions:
  1. Can the MTG FCI cloud mask be used to remove false radar echoes (anaprop, sea clutter)?
  2. Is MTG LI lightning data consistent with the radar, and does it carry extra information?
- Data: EUMETSAT Data Store, 12-09 23:50 … 12-12 18:40, 10 min slots. 394 slots (8 slots missing at the source, 12-10 09:10–10:10).
  - Cloud mask: EO:EUM:DAT:0678
  - Lightning: LI Accumulated Flashes, EO:EUM:DAT:0686
- Input: `cynowcast.ingest.eumetsat` (MTG geos 2 km → radar grid, nearest-neighbour sampling).
- Script: `experiments/exp011_satellite_qc.py`. Result: `experiments/results/exp011.json`. Figure: `fig/exp011_clear_sky_echo.png`.
- Decision: not put into operation. Data collection continues (`cynowcast-eumetsat` service).

### Access and latency

| Product | Collection | Latency (end of sensing → available) | Size |
|---|---|---|---|
| LI lightning (10 min accumulation) | 0686 / 0691 | ~6 min | 0.3–3 MB |
| FCI L1c image (full disc, 40 chunks) | 0662 | ~7 min | 730 MB (chunk ~18 MB) |
| Cloud mask / cloud type / GII | 0678 / 0680 / 0683 | ~16 min | 4–20 MB |
| H SAF precipitation rate (IR+MW) | 1086 | ~26 min | 3.7 MB |
| SEVIRI IODC (Meteosat-9, 45.5°E; a steeper view of Cyprus) | MSG:HRSEVIRI-IODC | ~8 min | 128 MB |

Notes:
- The Data Store delivers ~0.06 MB/s per stream. Backfilling needs parallelism; in operation, one file every 10 min is no problem.
- Codes:
  - `cloud_state`: 0 = space, 1 = clear (dominant over the Sahara), 2/3 = cloudy
  - geos row 0 = south (`y[0] = 1`)
- The geographic mapping was checked visually: radar echoes lie inside the cloudy area.

### 1. QC with the cloud mask

Fraction of radar echoes in "clear" pixels (raw ≥ 7 dBZ / ≥ 30 dBZ):

| Clear-mask erosion | ≥ 7 dBZ | ≥ 30 dBZ |
|---|---|---|
| 0 km | 0.207 | 0.384 |
| 5 km | 0.086 | 0.187 |
| 10 km | 0.041 | 0.104 |

The effect of latency (same slot, slot 10 min and 20 min earlier) is negligible: 0.086 → 0.087.

By time of day (5 km erosion): night 00–04 UTC 0.10–0.20, day 12–18 UTC 0.00–0.03.

Independent check, AWS stations: in 10 min windows where the radar sees rain at a station, the fraction in which the station also measures rain.

| Satellite mask (5×5 km) | n | Station wet fraction |
|---|---|---|
| clear | 42 | **0.548** |
| cloudy | 68 | 0.441 |
| mixed | 89 | 0.416 |

**Finding:**
- Clear-sky echoes do not cluster in a single false-echo area; they spread across the whole rain area (figure).
- The stations show these echoes are as real as the cloudy ones.
- The night/day difference suggests the mask misses low/warm rain clouds at night (IR only).
- **The cloud mask cannot be used as hard QC; it deletes real rain.** PFO's false echoes over the sea at night need another approach: dual-pol ρHV/ZDR texture or two-radar consistency.

### 2. Lightning (LI)

- 1 919 lightning flashes in the area over 3 days; 390 inside the area the radar observes.
- How close lightning inside the radar coverage is to strong echoes:

| Tolerance | ≥ 20 dBZ | ≥ 30 dBZ | ≥ 35 dBZ |
|---|---|---|---|
| 4 km | 0.00 | 0.00 | 0.00 |
| 15 km | 0.13 | 0.05 | 0.00 |
| 30 km | 0.32 | 0.27 | 0.00 |

- The clearest cluster, 12-11 10:40–11:20: north of Girne (Kyrenia), over the sea (35.62–35.68 N, 33.8 E), 40–48 flashes per slot.
  - The radar sees at most 7–21 dBZ within 40 km.
  - Because of the Beşparmak (Kyrenia) range, LCA sees this area only from 2.2°, i.e. from a height of ~3–4 km.
  - X-band attenuation and LI parallax may also play a part: cloud top at ~8 km, shift ~10 km to the north-east.
- **Finding:**
  - Lightning may point to convection the radar does not see or sees only weakly; this is valuable for the blind zone north of Girne.
  - But there are only a few clusters in 3 days; there is no parallax correction; the LI false-detection rate is unknown.
  - Not enough for operational use.

### Future

- Re-evaluate with LI during summer convection (June–October). Data is now accumulating continuously.
- Parallax correction: cloud-top height can come from the MTG CTTH product (EO:EUM:DAT:0681).
- Possible uses:
  - add "lightning in the area" information to the interface
  - lower confidence for the northern blind zone
  - feed it to the ML model as an extra channel
- Satellite rain (H SAF h40B, 26 min latency) could be considered for systems arriving from beyond the radar's 250 km range. It does not look necessary for a 60 min horizon.

### Appendix: EXP-012 — satellite data as blend features

- Question: If hard QC does not work, do the cloud mask and lightning add information to the blend as **soft** features?
- Setup:
  - EXP-010's 172 200 points; 168 600 of them have satellite data.
  - Realistic latency: cloud mask from the slot 20 min before t0, lightning from the last 20 min.
  - Features: cloudy fraction within 5/15/30 km of the point, lightning within 30 km (log1p).
  - The logistic blend was refitted with these features, leave-one-day-out cross-validation.
- Script: `experiments/exp012_satellite_features.py`. Result: `experiments/results/exp012.json`.

| Model | BSS 9 / 19 / 28 / 37 / 47 / 56 min | "Başlıyor" ("starting") POD / FAR / CSI |
|---|---|---|
| blend (EXP-010) | 0.538 / 0.429 / 0.339 / 0.273 / 0.210 / 0.162 | 0.195 / 0.234 / 0.184 |
| + cloud 5 km | 0.537 / 0.429 / 0.338 / 0.273 / 0.209 / 0.161 | 0.194 / 0.234 / 0.183 |
| + cloud 5/15/30 km | 0.536 / 0.428 / 0.338 / 0.272 / 0.209 / 0.161 | 0.193 / 0.232 / 0.182 |
| + lightning 30 km | 0.538 / 0.429 / 0.339 / 0.273 / 0.210 / 0.162 | 0.195 / 0.235 / 0.184 |
| + cloud + lightning | 0.536 / 0.428 / 0.338 / 0.272 / 0.209 / 0.161 | 0.193 / 0.232 / 0.182 |

- **Finding: no contribution.** The difference is at noise level and slightly negative.
  - In these winter cases the rain is already inside the cloud, and the radar sees it directly. The cloud mask tells nothing the radar does not already know.
  - Lightning is present at only 316 points (0.2%); there are no examples to learn from.
- **Cases where the satellite could help** (absent from this dataset):
  1. Summer convection: cloud-top cooling (FCI IR 10.5 µm, 7 min latency) shows a new cell 15–30 min before rain starts. The radar sees it only once rain forms.
  2. Northern blind zone: lightning and cloud tops could show convection in the Beşparmak shadow.

  Both need summer data and parallax correction. Data is accumulating via `cynowcast-eumetsat`; retry with the same script after June.

</details>
