---
title: "Cyprus Department of Meteorology weather radar network (Rizoelia/LCA + Nata/PFO)"
link: "https://agromet.dom.org.cy/stations_data/radar"
year: 2017
kind: dataset
tags: [radar, x-band, dual-pol, gamic-hdf5, cyprus, beam-blockage, calibration]
relevance: 3
status: read
---

# Cyprus DoM radars (LCA + PFO)

## TL;DR
- Two **X-band, dual-pol (simultaneous H+V), Doppler** radars: Larnaca/Rizoelia (**LCA**, 34.93654N 33.56654E, h=100 m) and Paphos/Eliovounos-Nata (**PFO**, 34.77085N 32.54716E, h=392 m). Manufacturer **Radtec**, signal processor **GAMIC ENIGMA (Enigma3+/Enigma4 dualpol)**, software GAMIC **FROG/MURAN**. Operational since 2017 (LCA October 2017, PFO January 2018).
- The published files are **GAMIC HDF5, not ODIM_H5** (`/what/object=PVOL`, `scan0..scan7`, `moment_N`). The current `LONGRANGE` template: 8 PPIs (0.5, 1.36, 2.22, 3.08, 4.02, 5.67, 9.62, 18.0 deg), 100 m gate, 1 deg azimuth, range LCA 249 km / PFO 350 km, PRF 400 Hz, Nyquist ~3.3 m/s, volume ~3.3 min, file interval ~9.3 min.
- **Critical risks:** (1) the ray/scan timestamps in LCA files are **shifted by +2 hours** (local time labelled as 'Z'); (2) Loulli et al. 2025 report a calibration offset of **≈ −19…−20 dB** against GPM for 2018–2020; (3) **no RHOHV**; (4) the radars are switched off in the dry season (≈May/June–September/October).

## What it means for cynowcast
- For Girne (Kyrenia) (35.335N 33.319E) the **primary radar is LCA**: range 49.6 km, azimuth 333 deg. PFO: 94.2 km, azimuth 48 deg, and behind Troodos.
- Precomputation (Copernicus GLO-90 DSM, 4/3 Earth, 1 deg beam, single ray profile; see `copernicus-dem.md`, `bech-2003-beam-blockage.md`):

| Radar | El. (deg) | Beam centre above Girne (m ASL) | CBB (Girne) |
|---|---|---|---|
| LCA | 0.50 | ~711 | 0.96 (289 m obstacle at 9.4 km – DSM, to be verified) |
| LCA | 1.36 | ~1459 | 0.03 |
| LCA | 2.22 | ~2201 | 0.00 |
| PFO | 0.50 | ~1738 | 1.00 (Troodos, 22–32 km) |
| PFO | 1.36 | ~3156 | 0.51 |
| PFO | 2.22 | ~4566 | 0.00 |

  → The practical "lowest usable beam" for the Girne point: **LCA 1.36 deg** (≈1.0–1.9 km layer). PFO is clear only at 2.2 deg and above, and that is above the freezing level in winter (see Open questions).
- For the nowcast, not only the point but also **upstream (W/NW/SW, the sea)** matters → a composite is needed; PFO sees the western sea well.
- Download: each file is ~33–40 MB, 2 radars × ~155 files/day ≈ **10+ GB/day**. The server supports HTTP Range; with `fsspec` + h5py only the wanted sweep/moment can be read (test: LCA `sweep_0` metadata + DBZH ≈ 4.2 MB transfer).
- Components: ingest (EXP: GAMIC reader + time correction), QC (Gabella + PBB), calibration offset parameter `zcal_db`, composite (QI-weighted), Z-R.

## Details
**Sources and verified metadata**
- data.gov.cy dataset 1067 "Τρέχουσες Εικόνες Μετεωρολογικού RADAR" (CC BY 4.0) — https://datadev.ouc.ac.cy/en/dataset/1067 . Location CSV ("Θέσεις Radar Τμήματος Μετεωρολογίας", resource 2691):
  ```
  Larnaka (Rizoelia),1/1/2017,Land (fixed),17608,34.93654°N,33.56654°E,UTC+2,Intensity of precipitation
  "Pafos (Eliovounos, Nata)",1/1/2017,Land (fixed),17602,34.771039°N,32.547502°E,UTC+2,Intensity of precipitation
  ```
  JPEG products: CAPPI mosaic (2 km), PPI, MAX (18 km cut-off), Doppler; about every 10 min; range "mostly 200 km".
- WMO WIS2 discovery metadata `urn:wmo:md:cy-dom:weather.radar` (created 2024-10-08, data policy **core**, "experimental") — https://wis2-gdc.weather.gc.ca/collections/wis2-discovery-metadata/items/urn:wmo:md:cy-dom:weather.radar?f=json . WSI: `0-196-0-17602` (Eliovounos, Nata, Pafos), `0-196-0-17608` (Rizoelia, Larnaka). Data link: `https://www.dom.org.cy/RADAR_DATA/` ("Raw RADAR Data download in HDF5 [experimental]"); MQTT topic `cache/a/wis2/cy-dom/data/core/weather/experimental/surface-based-observations/radar` (global brokers: meteo.fr, NOAA, CMA, INMET; `mqtts://everyone:everyone@globalbroker.meteo.fr:8883`). Licence: free, attribution requested.
- WMO Weather Radar Database (WRD, run by MGM) — https://wrd.mgm.gov.tr/Radar/List (`POST /Radar/Search` JSON):
  - "Rizoelia, Aradippou": WSI 0-21010-0-667, X-band, Solid State TX, pol "D" (dual), beamwidth 1.0, elev 117 m + tower 15 m, install 2017-05-01, manufacturer **Radtec**, signal processor **Enigma 4**.
  - "Eliovounos": WSI 0-21010-0-728, X-band, Solid State, install 2017-10-10, Radtec, elev 60 m + 20 m (**looks wrong**: 392 m in the file, DSM 360 m), pol "S" (the file is dual-pol → the WRD record is old, last updated 2019).
  - History: **Kykkos** C-band EEC radar, 34.98N 32.73E, 1310 m, installed 1996-05-01, status **Closed**.
- Procurement: June 2013, ~€4.5M, 13-year contract with Space Hellas AE (2 radars + maintenance for Larnaca and Paphos airports; target March 2014) — https://www.cyprusprofile.com/articles/weather-radars . (Actual operation 2017–2018.)
- Scientific: Loulli et al. 2025 (`loulli-2025-xband-gpm-calibration.md`): X-band dual-pol; 8 PPI scans; 1 deg azimuth; range 150 km (Oct 2017–May 2020) → 250 km (Nov 2020–); volume ~3 min; 5–10 min between volumes; moments ZH, ZV, ZDR, PHIDP, KDP, VH, VV, SNRH, SNRV, UZH, UZV, WH, WV; elevation sets changed in 2020; LCA PRT 2.0e-3 → 1.7e-3 s (2022–23).

**Values read from a live file** (2026-12-12, `LONGRANGE_LCA_20261212130807_00.h5`, `LONGRANGE_PFO_20261212131129_00.h5`; only the header was read, via HTTP range)
- `/what`: `object=PVOL`, `sets=8`, `version=9`, `date='2026-12-12T13:08:07.000Z'`.
- `/where`: LCA `lat=34.93654 lon=33.56654 height=100.0`; PFO `lat=34.77085 lon=32.54716 height=392.0`.
- `/how`: `template_name=LONGRANGE`, `sdp_manufacturer=GAMIC`, `sdp_name='Enigma3+/Enigma4 dualpol'`, `software=FROG`, `sw_version=Muran-4_4_3p23…`, `azimuth_beam=1.0`, `elevation_beam=1.0`, `host_name=radlca`.
- `scanN/how`: `radar_wave_length=0.03276 m` (≈9.15 GHz), `PRF=400`, `pulse_width_us=1.25` (0.5/0.8/1.25/2 µs available), `range_step=100 m`, `range=249000` (LCA) / `350000` (PFO), `ray_count=361/360`, `angle_step=1.0`, `scan_speed=15 deg/s`, `time_samples=48`, `nyquist_velocity=3.276` (LCA) / `3.351` (PFO), `unfolding=None`, `gas_attenuation=0.016 dB/km`, `txd_peak_power=167 kW` (contradicts WRD "Solid State"; not verified), `ant_gain_h=44.5 dB`, `zdr_offset=0`, `phidp_offset=0`, `clutter_filter_number=1`, `dbz0_h=-44.33 dBZ` (LCA).
- Elevations (same for both radars): **0.500, 1.362, 2.219, 3.082, 4.021, 5.669, 9.619, 18.001** deg; sweep duration ~25 s → volume ~3 min.
- Moments (every sweep, 13 of them): `Zh, Zv` (UV16, −64…128 dBZ), `UZh, UZv` (UV8, −32…95.5), `ZDR` (UV8, ±6.35 dB → 0.05 dB step), `Vh, Vv` (UV16, ±Nyquist), `Wh, Wv` (UV8), `PHIDP` (UV8, ±180 deg → **~1.4 deg step**), `KDP` (UV8, ±15 deg/km), `SNRh, SNRv` (UV8, 0…127.5 dB). **No RHOHV, SQI or CCOR.** Data is gzip, chunk = whole sweep.
- **Time error:** in LCA, `scan0/how/timestamp='2026-12-12T15:07:30.162Z'` and `ray_header.timestamp` also show 15:07:30 UTC; the file name and `/what/date` are 13:08:07Z, HTTP `Last-Modified` is 13:13:10 GMT. In PFO, `/what/date` = scan0 timestamp = 13:11:29Z (consistent). xradar takes the time coordinate from ray_header → LCA data appears **2 hours ahead**.
- File list: on the https://agromet.dom.org.cy/stations_data/radar page, `/uploads/radars/LONGRANGE_{LCA|PFO}_{YYYYmmddHHMMSS}_00.h5` (observed: 14+14 files, ~2.2 hours). The time in the file name is **UTC** (matches Last-Modified). LCA and PFO are offset by ~3 min (e.g. 13:08 / 13:11).

**Reading example**
```python
import fsspec, xarray as xr
url = "https://agromet.dom.org.cy/uploads/radars/LONGRANGE_LCA_20261212130807_00.h5"
f = fsspec.filesystem("http").open(url, block_size=256*1024, cache_type="blockcache")
swp = xr.open_dataset(f, engine="gamic", group="sweep_1",
                      reindex_coord=dict(angle=dict(start_angle=0, stop_angle=360, angle_res=1.0, direction=1)))
# LCA time correction (check against the file name):
swp = swp.assign_coords(time=swp.time - np.timedelta64(2, "h"))
```

## Open questions
- Calibration: have the −18.7/−19.9 dB (LCA) and −19.8/−9.1 dB (PFO) offsets from Loulli 2025 been applied to today's data, or is the raw `Zh` still offset? → We must do our own bias check with GPM/rain gauges or the Cyprus AWS.
- Is the LCA +2 hour error permanent (does it change with summer time)? It is unclear why `/what/date` differs from scan0 by 37 s.
- `Zh` vs `UZh`: has the GAMIC Doppler clutter filter been applied (`clutter_filter_number=1`)? With a Nyquist of 3.3 m/s the Doppler filter should be weak.
- Are other templates (e.g. short range, high PRF) scanned in the ~9.3 min gap between files? Only LONGRANGE is published.
- Does the WIS2 / `dom.org.cy/RADAR_DATA/` archive keep data longer? (The ≈2.5 hour limit makes collecting past data hard → our own archive crawler is a must.)
- Is the dry-season shutdown (May–October) still in force? There may be no data for convective events in summer.
- Is the 0.5 deg LCA blockage at 9.4 km real, or is it buildings/trees in the DSM? Empirical check: clutter frequency map on dry days + azimuthal Z contrast on rainy days.
