---
title: "KNMI Data Platform radar precipitation datasets (Netherlands)"
link: "https://dataplatform.knmi.nl/dataset/nl-rdr-data-rtcor-5m-1-0"
year: 2008
kind: dataset
tags: [radar-composite, gauge-adjusted, open-data, cc-by, netherlands, benchmark]
relevance: 2
status: read
---

# KNMI radar (KDP)

## TL;DR
- KNMI publishes Dutch radar products as open data under **CC BY 4.0**: 5 min, 1 km, HDF5 (NetCDF4 too); real time + archive since 2008.
- Access via the KNMI Data Platform (KDP) Open Data API: an API key is required, but an **anonymous key** is published on the page (shared 50 req/min, 3000 req/hour); a registered key gets 1000 req/hour.
- Read directly with the pysteps `knmi_hdf5` importer; the "KNMI dataset" of DL papers such as SmaAt-UNet / Rainformer is derived from this archive.

## What it means for cynowcast
- It has nothing to do with Cyprus; but with its combination of **gauge-adjusted radar + 5 min + long archive + open licence**, it is the cleanest public data for running our pipeline (pysteps extrapolation → point time series → onset/duration metrics) on a "real" verification set.
- One event day ≈ 288 files; they are small (KB–MB range), so a few hundred events fit on a 16 GB disk.
- We can practise point-forecast verification on a gauge-adjusted field and write the code in advance for the verification we will do in Cyprus with the AWS (10 min).

## Details
- Key datasets (KDP names):
  - `nl_rdr_data_rtcor_5m` v1.0 – real-time, rain-gauge-corrected 5 min accumulation; NL+BE+DE radars; archive `nl_rdr_data_rtcor_5m_tar` (2018→).
  - `radar_reflectivity_composites` v2.0 – simple reflectivity composite at 1500 m (Herwijnen + Den Helder), 5 min; archive `radar_tar_refl_composites` (2008→).
  - `rad_nl25_rac_mfbs_em_5min` v2.0 – climatologically gauge-adjusted 5 min accumulation, 1 km, extended mask (bbox 50.6–53.7N, 3.2–7.4E), 2007-12-31→, ~1 month latency.
- Licence: CC BY 4.0 ("No use limitations").
- API (file based): `GET https://api.dataplatform.knmi.nl/open-data/v1/datasets/{name}/versions/{ver}/files` → `.../files/{filename}/url` → temporary download URL. For new files the Notification Service (MQTT) is recommended instead of polling; excessive polling counts as "abuse".
- DL benchmark derivative: SmaAt-UNet (Trebing et al. 2021, arXiv:2007.04417) built the "NL-50" (50% rainy pixels, ~4 GB) and "NL-20" (~16.5 GB) subsets from 2016–2019 KNMI 5 min maps; there is no direct download, you ask the authors by email; they can be regenerated with `create_dataset.py` in the repo. Also the 4TU archive: https://data.4tu.nl/articles/_/12675278/1 (5 min, 1 km², two C-band radars).

## Open questions
- The anonymous key expires; get the current key from the developer portal page.
- Single file size is not on the page; download one file and measure it (expected < 1 MB).
