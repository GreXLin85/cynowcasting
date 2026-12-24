# Data sources

The forecast's only primary input is the two radars of the Cyprus Department of Meteorology. Ground observations are for calibration and verification.
This page lists each source's address, format and pitfalls. Items were checked directly against the files and endpoints; those that could not be checked are marked "(claim)".

## In short

| Source | What it gives | Frequency | Where it is used |
|---|---|---|---|
| [Radar files](#radar-files) | LCA and PFO volume scans | ~9 min 20 s | The forecast itself |
| [AWS stations](#aws-stations) | 10-min rainfall at 53 stations (south only) | 10 min | Calibration, verification |
| Netatmo | 25 personal rain gauges | 5 min | Northern calibration, verification |
| SYNOP (OGIMET) | 14 stations, "was there rain in the last hour?" | hourly | Verification |
| EUMETSAT MTG | Cloud mask, lightning | 5–10 min | Telegram ⚡ line |
| Copernicus DEM | Terrain height | once | Beam blockage |

## Radar files

> **The most important pitfall:** the site keeps files for only the **last ~2.5 hours**. There is no historical archive; if the collector stops, that period is lost forever.

| | |
|---|---|
| List page | `https://agromet.dom.org.cy/stations_data/radar` (HTML; `/uploads/radars/*.h5` links) |
| File name | `LONGRANGE_{LCA\|PFO}_{YYYYMMDDHHMMSS}_00.h5`; time is **UTC**, volume start |
| Interval | ~9 min 20 s (560 s). ~3–4 min offset between LCA and PFO |
| Size | Raw LCA ~33 MB, PFO ~41 MB; reduced ~4–9 MB |
| Format | **GAMIC HDF5** (not ODIM). `/scan0..scan7`, `/scanN/moment_K`, `ray_header` |
| Band | **X-band**, dual polarization (claim: [Loulli 2024](../research/papers/loulli-2024-cyprus-radar-calibration.md)) |
| Processor | GAMIC Enigma3+/Enigma4, software FROG/Muran |

### The two radars

| Code | Location | Latitude | Longitude | Height | Range | Distance / bearing to Girne (Kyrenia) |
|---|---|---|---|---|---|---|
| LCA | Larnaca (Rizoelia) | 34.93654 | 33.56654 | 100 m (DEM: 121 m) | 249 km | 50.0 km / 333° |
| PFO | Paphos (Nata) | 34.77085 | 32.54716 | 392 m (DEM: 360 m) | 350 km | 94.2 km / 48° |

### Which beam sees Girne?

The Beşparmak (Kyrenia) range blocks the lowest beam of both radars ([EXP-003](experiments/EXP-003-blockage-and-composite.md)). The lowest clean beam that represents Girne is **LCA 1.36°** (~1.4 km height). PFO sees Girne only at ~4.6 km; in winter this is around or above the melting level.

<details>
<summary>Beam height and blockage per elevation</summary>

Copernicus GLO-90 DEM + 4/3 Earth model + Bech (2003) PBB. h = beam height over Girne, CBB = cumulative beam blockage fraction (1 = fully blocked).

| Radar | 0.50° | 1.36° | 2.22° | 3.08° |
|---|---|---|---|---|
| LCA → Girne | h=684 m, **CBB=1.0 (blocked)** | h=1437 m, CBB=0.20 ✓ | h=2186 m, 0.0 | h=2942 m, 0.0 |
| PFO → Girne | h=1737 m, **CBB=1.0** | h=3156 m, **CBB=1.0** | h=4568 m, 0.0 ✓ | h=5993 m, 0.0 |

Figure: [`experiments/fig/exp003_cbb.png`](experiments/fig/exp003_cbb.png).
</details>

### Things to watch for inside the files

1. **LCA's scan times are local time (UTC+2) but labelled "Z".** PFO is correct. That is why the time is taken from the file name (`ingest/gamic.py`).
2. Rays don't start at 0° (e.g. 56.5°); they must be sorted by azimuth.
3. Some scans have 361 rays (one ray overlaps).
4. The calibration is **9–20 dB low** compared with the GPM satellite and varies over time (claim, Loulli 2024). That is why intensity is calibrated against ground observations ([EXP-002/004](experiments/EXP-002-004-calibration.md)).

<details>
<summary>Scan strategy and moments</summary>

**Scans (same on both radars):** 8 elevations: 0.50, 1.36, 2.22, 3.08, 4.02, 5.67, 9.62, 18.0°. 360–361 rays (1°), 100 m range gates, PRF 400 Hz. A volume takes ~3 min (~25 s per scan).

**Moments:** `Zh, Zv, UZh, UZv` (dBZ; U = without clutter filter), `ZDR, KDP, PHIDP, SNRh, SNRv, Vh, Vv, Wh, Wv`. **No RHOHV.**

**Decoding:** `value = dyn_range_min + (raw-1)·(max-min)/(2^bits-2)`, `raw==0` → undetect.

**Reduction** (`ingest/reduce.py`): moments `Zh, UZh, ZDR, KDP, PHIDP, SNRh, Vh`. Where Zh is empty, the other moments are zeroed (except UZh/scan0), gzip-4. The file is still valid GAMIC. All 8 elevations are kept ([runbook, storage](runbook.md#storage)).

**Raw archive:** rainy raw volumes (`data/keep`) are recompressed losslessly with Zstandard; reading them needs `import hdf5plugin`.
</details>

## AWS stations

The Department of Meteorology's 53 automatic stations give 10-minute rainfall. **They are all in the south; there are no stations in Girne or the north.** The site shows only the latest window, so the collector records it on every loop.

<details>
<summary>Endpoints</summary>

| | |
|---|---|
| Station list | `GET https://agromet.dom.org.cy/stations_data/get_stations` → name, latitude, longitude, height |
| Last 10 min | `GET https://agromet.dom.org.cy/stations_data/get_stations_data` → `station_rain` (mm/10 min), temperature, humidity, wind |
| Time | `date_time` = **local time** window ("15:10 - 15:20, 12/12/2026") |
| Record | `data/aws/obs.jsonl` |
</details>

## Other sources

<details>
<summary>WIS2, radar images, DEM</summary>

- **WMO WIS2:** `urn:wmo:md:cy-dom:weather.radar`. Data URL `https://www.dom.org.cy/RADAR_DATA/` (directory listing gives 403). Notification topic `cache/a/wis2/cy-dom/data/core/weather/experimental/surface-based-observations/radar`; global brokers `globalbroker.meteo.fr:8883`, user/password `everyone`. The NOAA S3 cache keeps ~61 hours (for backfilling). `synop` and the DoM WRF model are also published.
- **Images:** `https://www.dom.org.cy/RADAR_IMG/RADAR_Static.png`, `RADAR_Animation.gif`, `RADAR_LCA_MAX_Static.png`, `RADAR_PFO_MAX_Static.png`.
- **DEM:** Copernicus GLO-90 COG, `https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_N{34,35}_00_E{032,033,034}_00_DEM/...tif` (6 tiles, 5.5 MB).
</details>

## Additional sources we evaluated

Source cards are under `research/datasets/`. "Tested" = access confirmed with a real request.

| Source | What it adds | Status |
|---|---|---|
| Our own rain gauge in Girne (ESP32 + tipping bucket, ~$20–40) | Minute-by-minute ground truth in Girne | proposal |
| Netatmo `getpublicdata` (free) | 25 gauges: 3 on the north coast, 6 in Nicosia (Lefkoşa), none in Girne | used |
| NWP: Open-Meteo, ECMWF Open Data, DWD ICON-EU | CAPE, freezing level, model rainfall | tried, no benefit ([EXP-013](experiments/EXP-013-nwp-features.md)) |
| MTG cloud mask and lightning | Quality control, thunder | no benefit in winter ([EXP-011](experiments/EXP-011-mtg-satellite.md)); lightning is used in alerts |
| Turkish MGM Antalya/Hatay radar images | Systems approaching from the north | tested; the colour palette needs decoding, "all rights reserved" |
| METAR (LCPH, LCLK; LCEN on OGIMET) | Independent rain and storm observations | tested |
| Weather Underground PWS | More personal stations | proposal; no automated scraping |
| Blitzortung | Lightning within seconds | needs your own receiver (~€300) |
| Israel IMS radar, RainViewer | — | dropped: doesn't see Cyprus well / images only |
