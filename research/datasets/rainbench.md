---
title: "RainBench: Towards Global Precipitation Forecasting from Satellite Imagery"
link: "https://arxiv.org/abs/2012.09670"
year: 2021
kind: dataset
tags: [benchmark, global, imerg, era5, satellite, medium-range]
relevance: 1
status: skimmed
---

# RainBench

## TL;DR
- de Witt et al. (AAAI 2021, FDL): a **global** precipitation forecasting benchmark that combines SimSat (satellite simulated from IFS), ERA5 and IMERG + the PyRain data loader.
- Resolution 5.625° and 1.40625° (memmap); lead times of hours to days (e.g. 24/72/120 h) — not nowcasting.
- Data is in the GCS `aaai_release` bucket (with a Google account); code: https://github.com/FrontierDevelopmentLab/PyRain.

## What it means for cynowcast
- On the 1.4° grid Cyprus is 1–2 cells; **useless** for a 0–60 min point forecast at minute resolution. Noted only for literature context (satellite-based global precipitation forecasting).
- If we need Cyprus history, we take IMERG/ERA5 directly from the source (see gpm-imerg.md, era5.md).

## Details
- Source options: `simsat`, `simsat_era`, `era16_3` (2016→), `era` (1971→ / 2000→ IMERG target).
- Model: ConvLSTM baseline; `run_benchmark.py --sources simsat_era --imerg`.

## Open questions
- None (out of scope).
