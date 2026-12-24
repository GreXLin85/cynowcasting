# Architecture: how does the system work?

cynowcast downloads and cleans the radar files, merges the two radars into one map covering all of Cyprus, moves the rain 60 min forward and turns the result into one sentence for any location on the island.
This page describes the parts and the flow between them. To run it, see the [runbook](runbook.md); for the reasons behind the choices, see the [decisions](README.md#decisions).

## Flow

```mermaid
flowchart TD
  subgraph Toplama["Collection"]
    R[agromet.dom.org.cy<br/>LCA + PFO radar files] -->|every 60 s| COL[collector]
    COL --> RED[(reduced scans)]
    COL --> AWS[(AWS station rainfall)]
    EU[EUMETSAT] --> SAT[(satellite: cloud, lightning)]
    NA[Netatmo] --> GR[(ground observations)]
    SY[OGIMET SYNOP] --> GR
  end
  subgraph Tahmin["Forecast loop (run.py)"]
    RED --> QC[cleaning: interference, clutter]
    QC --> CMP[merging the two radars, 1 km grid]
    CMP --> NOW[STEPS + RainNet, 60 min]
    NOW --> PRD[(product: ens.npz, PNG frames)]
  end
  subgraph Sunum["Delivery"]
    PRD --> API[FastAPI :8000]
    API --> WEB[Next.js :3000]
    API --> TG[Telegram bot]
  end
  GR --> VER[verification and accuracy]
  PRD --> VER
```

## Four core principles

1. **With no observation, we say "no data"**, never "no rain". Areas the radar can't see stay flagged throughout the forecast.
2. **The series starts at "now".** Data typically arrives 7–17 min late; the series is shifted by that amount. If the data is older than 25 min, a warning is shown; if older than 40 min, no forecast is shown.
3. **A point is a neighbourhood.** We don't look at a single pixel. The neighbourhood grows with lead time; the probability is computed over "ensemble members × pixels".
4. **Uncertainty is given as a range:** "10–20 min". We don't give false precision.

## Parts

### 1. Collection

Radar files stay on the site for only ~2.5 hours, so the collector runs all the time.
Each raw file is reduced (8 elevations, ≈4–9 MB per file). A raw copy of rainy scans is also kept.
The same loop also records 10-minute rainfall from the AWS stations.

### 2. Forecast loop

`run.py --loop` checks every 45 s for a new LCA/PFO pair. If there is one:

1. The files are read, and the interference at Paphos and the clutter are removed ([ADR-010](decisions/ADR-010-interference-filter.md), [ADR-008](decisions/ADR-008-clutter-and-vpr.md)).
2. The two radars are merged by taking the larger value at each pixel; the Paphos beam joins if it is ≤ 3.5 km high ([ADR-009](decisions/ADR-009-two-radar-merge.md)).
3. dBZ is converted to rainfall (Z = 200·R^1.6). STEPS works on the raw rainfall; the calibration offset is applied only to intensity ([ADR-005](decisions/ADR-005-calibration.md)).
4. A 20-member STEPS ensemble and RainNet run at 2 km, and the result is upsampled to 1 km ([ADR-003](decisions/ADR-003-nowcast-method.md), [ADR-007](decisions/ADR-007-rainnet-blend.md)).
5. The product is written under `data/products/<t0>/`; the `latest` link is updated atomically.

### 3. Delivery

- **API** (FastAPI, :8000) extracts a series and an event summary from the product for the requested point. The point probability is a logistic blend of STEPS and RainNet.
- **Web** (Next.js, :3000) forwards `/api/*` requests to the API. Pages: home page, `/isabet` (accuracy), `/gecmis` (history).
- **Telegram bot** makes an alert decision on every new product. The text and thresholds are the same as on the web.

### 4. Verification

Each product's forecast at ~93 points is written to a log. These forecasts are compared with SYNOP, Netatmo and AWS observations.
The results appear on the `/isabet` and `/gecmis` pages. User rain reports are recorded for the same purpose.

<details>
<summary>Detailed data flow (with file paths)</summary>

```
 agromet.dom.org.cy (last ~2.5 h)          NOAA S3 WIS2 cache (last ~61 h)
          │ every 60 s                               │ one-off
          ▼                                          ▼
 ingest/collector.py ── download ──► data/raw ──► ingest/reduce.py ──► data/reduced/*.h5  (8 elevations, ≈4–9 MB/volume, kept forever; raw of rainy ones in data/keep)
          │                                     (if rainy, raw copy → data/keep, kept forever)
          └─ ingest/aws.py ──► data/aws/obs.jsonl (53 stations, 10-min rainfall)
 EUMETSAT Data Store ── ingest/eumetsat.py (5 min) ──► data/eumetsat/{clm,li}/*.npz  (MTG, cropped to the grid; EXP-011, archive only for now)
 (growing directories under data/ are symlinks to the /mnt/cydata extra disk)

 run.py --loop (every 45 s: is there a new LCA/PFO pair?)
   composite/series.pairs()          LCA time + PFO within ±6 min
   composite/series.build_frame()    gamic read → interference filter (polar, ADR-010) → qc (clutter v2 map, opt. attenuation/speckle/VPR) → 1 km grid
                                     → merging the two radars: larger value per pixel, PFO beam ≤ 3.5 km (ADR-009; NaN = no observation)
                                     → data/composites/*.npz (cache)
   dbz_to_rain (Z=200R^1.6, no offset)  STEPS on raw rainfall; MFB offset only on member intensity (ADR-005)
   nowcast/methods.forecast()        pysteps: LK motion + STEPS ensemble (runs at 2 km, upsampled to 1 km)
   nowcast/blend.rn_fields()         RainNet (DWD, torch CPU, 2 km) → ens.npz "rn" (ADR-007)
   ────────────────────────────────► data/products/<t0>/{ens.npz, now.npz, frames/*.png, meta.json}
                                     data/products/latest → symlink (atomic)
   calibration.update()              AWS ↔ composite pairs → data/cache/calibration.json

 service/api.py (FastAPI :8000)      point series + event summary from ens.npz (point/events.py)
   /v1/forecast?lat&lon  /v1/status  /v1/frames  /v1/frames/{png}
   point P = logistic(STEPS neighbourhood P, RainNet neighbourhood features) — nowcast/blend.py

 web/ (Next.js :3000)                /api/* → FastAPI (next.config.ts rewrites)
   App → Nowcast (sentence + 60-min bars + details) → RadarMap (MapLibre, collapsible)
```
</details>

<details>
<summary>Module table (<code>engine/src/cynowcast/</code>)</summary>

| Module | Responsibility | Note |
|---|---|---|
| `config.py` | Paths, radar locations, `ENGINE` settings | Operational choices live here; tied to the ADRs |
| `ingest/gamic.py` | GAMIC HDF5 reader | Rays are sorted by azimuth; time = file name |
| `ingest/reduce.py` | Raw → reduced GAMIC | 7 moments, gzip |
| `ingest/collector.py` | Continuous collector | Disk limits, manifest |
| `ingest/backfill.py` | Backfill from S3 | 3 threads, newest to oldest |
| `ingest/aws.py` | AWS station rainfall | Local time → UTC |
| `ingest/archive.py` | Lossless repacking of the raw archive to Zstandard | Needs `import hdf5plugin` |
| `ingest/eumetsat.py` | MTG cloud mask + lightning, cropped to the grid | Credentials in `~/.config/cynowcast/eumetsat.env` |
| `ingest/netatmo.py` | Personal station rainfall | Credentials in `~/.config/cynowcast/netatmo.env` |
| `qc/geometry.py` | Beam height, blockage from the DEM (Bech 2003) | `data/cache/lookup_*.npz` |
| `qc/interference.py` | Outside-transmitter interference: saturated ray + leakage into neighbours (ADR-010) | — |
| `qc/clutter.py` | Static clutter v1, dynamic clutter v2 (vertical continuity, ADR-008), speckle, Gabella | `data/cache/clutter_v2.npz` (daily) |
| `qc/vpr.py` | Vertical profile of reflectivity correction | Off by default (ADR-008) |
| `qc/attenuation.py` | PHIDP-based X-band attenuation | Off by default (ADR-002) |
| `composite/` | Grid (UTM36N 512² @1 km), merging, time series | |
| `nowcast/` | pysteps wrapper: 6 methods, 4 motion methods, 2 km mode | The observation mask is carried along too |
| `nowcast/rainnet.py`, `nowcast/blend.py` | RainNet (Keras → torch), STEPS+RainNet logistic blend | Coefficients in `blend_coef.json` (EXP-010) |
| `point/events.py` | Point series, probability, start/end ranges, Turkish sentence | "No data ≠ no rain" |
| `calibration.py` | Robust MFB offset (median, stations ≤800 m) | If there are too few samples, prior of +10 dB (ADR-005) |
| `calibration_regional.py` | Separate shrunk offset for the north (Netatmo h1 pairs); a multiplier applied only to API point intensity | Multiplier is 1 if there is no estimate (EXP-016) |
| `lightning.py` | MTG LI lightning around the point in the last 30 min (API `lightning`, Telegram ⚡) | `null` if there is no file |
| `eval/backtest.py` | Backtesting, metrics | CSI/POD/FAR, FSS, MAE, CRPS, Brier, onset; parallel on Modal with `accumulate/merge` |
| `render.py` | Blue ramp PNG | |
| `run.py` | Operational loop | |
| `service/api.py` | HTTP API | |
| `notify/telegram.py` | @cynowcastbot: alert decision (`decide`, pure function, tested), commands | Long polling (getUpdates) |
| `verify/ground.py` | SYNOP parsing (ww → rain in the last 1 hour yes/no), verification points, `log_forecasts()` | Point P series logged for every product |
| `verify/report.py` | POD/FAR/CSI/BSS for "rain in the next 60 min", by source and region | `report.truth` is the shared rule |
| `verify/accuracy.py` | Outcome of Telegram alerts + live verification summary | `GET /v1/accuracy`, web `/isabet` |
| `verify/history.py` | All forecasts for a point on one local day, "radar at that moment", ground observation, hit/false alarm/miss | `GET /v1/history*`, web `/gecmis` |
| `verify/user_reports.py` | User rain reports | `POST /v1/reports`, key `X-Report-Key` |

Experiments: `experiments/` (local) and `experiments/modal_app.py` (Modal: heavy CPU backtests, GPU ML). Interface state test: `experiments/make_demo_products.py` + `experiments/demo_api.sh <rain|stale|nodata|real>`.
</details>

<details>
<summary>Details on alerts, verification and user reports</summary>

**Telegram bot** (`notify/telegram.py`, service `cynowcast-telegram`)
- Makes an alert decision on every new product from the local `/v1/forecast` result. The text and thresholds are the same as in the interface.
- Commands: /durum (status), /bildir (report rain), /sessiz (mute), /ac (unmute) and location sharing.
- The "Yağmur başladı / Yağmıyor" ("Rain started / Not raining") buttons under an alert write to the `verify/user_reports` module.
- Alert rules: [runbook, Telegram](runbook.md#telegram-bot).

**History page** (`verify/history.py`)
- All forecasts for a point on one local day (Asia/Nicosia) are read from the `verify/fc` log.
- The "radar at that moment" value comes from the lead-0 value of later products.
- The classification uses the same rule as the accuracy page (`report.truth`, threshold 50%).
- User reports and their locations are not shown on this page.

**User reports** (`verify/user_reports.py`)
- Types: none, raining (+ intensity), started/stopped (+ "roughly when"), eased, intensified, stopping.
- At the time of recording, the last 12 products' P series at that point is stored. This way the start/stop time error can still be computed after the products are deleted.
- Records are in `data/verify/reports.jsonl`; results are in `report.json` under the `user_reports` key.
</details>

## Out of scope

Web Push notifications, PostGIS, an ESP32 ground sensor, VPR correction and ML models trained on the local archive. See the [project brief](project-brief-v0.2.md).
