---
title: "FMI — FMI-PPN probabilistic precipitation nowcasting (pysteps-based)"
link: "https://github.com/fmidev/fmippn-oper"
year: 2022
kind: project
tags: [pysteps, ensemble, operational, lucas-kanade, steps]
relevance: 3
status: read
---

# FMI-PPN (Finnish Meteorological Institute)

## TL;DR
- FMI's operational/research nowcast system: **Lucas-Kanade optical flow + pysteps STEPS ensemble**. The main author of pysteps, Seppo Pulkkinen, is from FMI (Pulkkinen et al., GMD 12, 4185, 2019).
- Default configuration (README): `ENSEMBLE_SIZE=24`, `MAX_LEADTIME=120` min, `NOWCAST_TIMESTEP=5`, `KMPERPIXEL=1.0`, `NUM_CASCADES=8`, `NUM_PREV_OBSERVATIONS=3`, `OPTFLOW_METHOD=lucaskanade`, `NORAIN_VALUE=1.5` (dBZ), `GENERATE_DETERMINISTIC=True` (extrapolation-only is also produced), `NUM_WORKERS=6`, `FFT_METHOD=pyfftw`.
- `fmidev/fmippn-oper` is archived (6★, last push 2022-03-03); the active successor is `fmidev/fmippn` (last push 2026-11-05).

## What it means for cynowcast
- **The most direct reference architecture:** almost the same as our plan (pysteps, CPU, 1 km, 5 min). We take its parameters as a starting point: LK with 3 past frames, 8 cascades, deterministic + ensemble together.
- CPU budget: 24 members × 24 steps × 8 cascades could be heavy on our single CPU → the Cyprus area is small (e.g. 256×256 km), so 12–24 members can be tried (EXP candidate: number of members vs CRPS vs run time).
- Copy the known-issue note: OpenMPI + dask conflict → `OMP_NUM_THREADS=1`; `SEED` 0…2³²−1.

## Details
- README "Known issues": numpy.random seed limit; OpenMPI/dask performance drop.
- Running: data source definition in `pystepsrc` + parameterisations in `ppn_config.py` (JSON override files under `config/`); `python run_ppn.py -c <config>`.
- `FIELD_VALUES`: output in dBZ or mm/h.
- An FMI news release announced pysteps going open source (https://en.ilmatieteenlaitos.fi/news/1132229346).

## Open questions
- How the radar nowcast is shown in FMI's public app/on ilmatieteenlaitos.fi (animation horizon, probability) has not been verified.
- Whether FMI open data has a nowcast product (WFS stored query) has not been verified.
- The differences between `fmidev/fmippn` (new repo) and `-oper`.
