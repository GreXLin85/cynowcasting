---
title: "pysteps example data (pySTEPS/pysteps-data)"
link: "https://github.com/pySTEPS/pysteps-data"
year: 2019
kind: dataset
tags: [pysteps, radar-composite, example-data, odim-hdf5, benchmark]
relevance: 3
status: read
---

# pysteps-data

## TL;DR
- The small radar/NWP/SAF archive used by the pysteps example scripts; GitHub repo, `master.zip` ~390 MB (repo size 389 272 KB), ~475 MB unpacked.
- 7 radar sources (FMI, MeteoSwiss, BoM, KNMI, OPERA, DWD, RMI) + MRMS + NWP (BoM/DWD/KNMI/RMI) + an NWC SAF CRR example; each is a single rain event, 5–15 min steps.
- No Cyprus data; it is for **testing pipeline mechanics**, not for climate/physical calibration.

## What it means for cynowcast
- Ideal for verifying our ingest → optical flow → extrapolation → point extraction chain end to end with a known event, before Cyprus data arrives (CI smoke test).
- The RMI example is read with the `odim_hdf5` importer → a reference test of the same importer path for our Cyprus ODIM files. (Note: RMI is a composite, ours is a polar volume; the volume→Cartesian step must be tested separately.)
- By reproducing exactly the results of the gallery examples in the pysteps documentation (STEPS, S-PROG, ANVIL, LINDA), we prove our setup is correct.

## Details
- Download (pysteps 2.1.0, `pysteps/datasets.py`):
  ```python
  from pysteps import datasets
  datasets.download_pysteps_data("~/pysteps_data", force=True)   # github.com/pySTEPS/pysteps-data/archive/master.zip
  datasets.create_default_pystepsrc("~/pysteps_data")            # ~/.pysteps/pystepsrc, backs up the old one as .1..5
  precip = datasets.load_dataset("mch", frames=14)                # 14 frames = 1 h 10 min; max 24 (MRMS 36)
  ```
  With `force=False` and a non-empty directory you get a `DirectoryNotEmpty` error. In pysteps 2.x `load_dataset` returns an **xarray.Dataset** (mm/h, dims [time, y, x], `stepsize` attr).
- Contents (from the git tree, MB unpacked):

  | folder | files | MB | importer | step | event (UTC) |
  |---|---|---|---|---|---|
  | radar/fmi | 160 | 151 | fmi_pgm / fmi_geotiff | 5 min | 2016-09-28 14:45, 2017-05-09 10:45 |
  | radar/mch | 120 | 7.1 | mch_gif | 5 min | 2015-05-15, 2016-07-11, 2017-01-31 |
  | radar/OPERA | 47 | 85 | opera_hdf5 | 15 min | 2018-08-24 18:00 |
  | radar/KNMI | 92 | 5.4 | knmi_hdf5 | 5 min | 2010-08-26 00:00 |
  | radar/bom | 205 | 12.9 | bom_rf3 | 6 min | 2018-06-16 10:00 |
  | radar/rmi | 79 | 12.3 | odim_hdf5 | 5 min | radqpe (including 2024-11-26) |
  | radar/dwd | 7 | 1.3 | dwd_hdf5 | 5 min | – |
  | mrms/2019 | 36 | 35.5 | mrms_grib | 2 min | 2019-06-10 |
  | saf/20180601 | 44 | 25.6 | saf_crri (NWC SAF CRR, MSG4 Europe) | 15 min | 2018-06-01 |
  | nwp/* | 4 | ~100 | bom/dwd/knmi/rmi NWP | – | blending examples |
  | aux/grid_files | 1 | 39 | – | – | – |
- Licence: there is no licence file for the repo as a whole; the README only says, for RMI, "may not be used for commercial purposes, attribution required". Let's use it only for internal tests/benchmarks and not redistribute it.
- Extra MRMS archive: `datasets.download_mrms_data(dir, start, end, timestep=2)` → `mtarchive.geol.iastate.edu` (Iowa State), 5 s delay per request.

## Open questions
- radar/dwd and rmi have no `_precip_events` entry (they are not called by load_dataset); they should be read directly with `io.archive.find_by_date` – to be tried.
- pysteps' `odim_hdf5` importer cannot read the Cyprus polar volume directly (it expects a composite/Cartesian grid) → gridding with wradlib/pyart is needed (the subject of streams A/B).
