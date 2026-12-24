# ADR-001: We collect the radar data ourselves and read it with our own reader

> **Decision:** We poll agromet every 60 s, read the files with our own h5py reader, and store them as reduced GAMIC.
>
> **Status:** accepted · Evidence: [EXP-001](../experiments/EXP-001-readers.md)

## Why?
- The source (agromet.dom.org.cy) keeps only the last ~2.5 hours. If we don't collect continuously, the data is lost.
- The files are not ODIM but [GAMIC HDF5](../glossary.md). Our own reader is the fastest: 0.18 s and 112 MB.
- A raw volume is 33–41 MB; the reduced one is ≈3.5 MB. Disk space was limited.

## Trade-offs
- The reduced file keeps only the lowest 5 scans and 7 moments. Raw data is kept only if it has rain, in a ≤1 GB rolling buffer.
- If the agromet page structure changes, the collector stops. Fallback path: S3 / WIS2.

<details>
<summary>Details</summary>

**Related:** [data-sources.md](../data-sources.md), [EXP-001](../experiments/EXP-001-readers.md), [gamic-hdf5](../../research/datasets/gamic-hdf5.md), [wis2-global-cache](../../research/datasets/wis2-global-cache.md)

### Context
- agromet.dom.org.cy keeps only the last ~2.5 hours. Each volume is 33–41 MB, ~11 GB a day for two radars.
- The files are not ODIM but **GAMIC HDF5**. The LCA internal timestamp is local time (+2 h), yet it is labelled "Z".
- There was ~16 GB of free disk space (now ~5 GB).

### Options
| Topic | Options |
|---|---|
| Reader | xradar · wradlib `read_gamic_hdf5` · our own h5py reader |
| History | none (collect only going forward) · WIS2 global cache (NOAA S3, ~61 h) |
| Storage | raw · reduced GAMIC (lowest 5 scans, 7 moments, gzip) · composite only |

### Decision details
1. **Our own h5py reader** (`ingest/gamic.py`). Rays are sorted by azimuth; time is taken from the file name.
2. **The collector polls** agromet **every 60 s**. At start-up it **backfills from S3** (`ingest/backfill.py`).
3. **Reduced GAMIC** is stored (≈3.5 MB/volume; where Zh=0, the other moments are set to zero). Raw volumes with rain are kept in a ≤1 GB rolling buffer.

### Evidence
| Reader (EXP-001) | time | memory | max. difference |
|---|---|---|---|
| own h5py | **0.18 s** | **112 MB** | 0 |
| xradar 0.13 | 1.39 s | 187 MB | 0 (reference) |
| wradlib 2.9 | 0.50 s | 257 MB | 0 |

With backfill, **776 volumes** (384 LCA + 392 PFO) were collected for 2026-12-09 23:50 – 12-12 14:00, giving a ~2.5-day test archive.

### Consequences
- The reduced files are still valid GAMIC, so xradar/wradlib can open them too.
- The WIS2 path can also serve as a fallback source (MQTT `globalbroker.meteo.fr`; delay ~3.5 min relative to the source). See `experiments/wis2_listen.py`.
- Risk: if the agromet page structure changes, the collector stops. In that case `HTTP` errors show up in the log, and the S3 path can be used as a fallback.

</details>
