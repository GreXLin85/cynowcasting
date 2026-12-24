---
title: "SEVIR: Storm EVent ImagRy dataset (MIT Lincoln Lab)"
link: "https://registry.opendata.aws/sevir/"
year: 2020
kind: dataset
tags: [deep-learning, benchmark, vil, goes-16, nexrad, us]
relevance: 1
status: skimmed
---

# SEVIR

## TL;DR
- ~10 000+ US storm events (2017–2019), each 4 hours, 384 km × 384 km, 5 min steps; NEXRAD VIL mosaic + GOES-16 ABI (VIS, IR 6.9 µm, IR 10.7 µm) + GLM lightning, aligned in space and time (Veillette et al., NeurIPS 2020).
- AWS Open Data `s3://sevir` (us-west-2), anonymous access; licence: "There are no restrictions on the use of this data."
- Total ~1 TB; VIL alone is 147 GB → does not fit on our 16 GB disk.

## What it means for cynowcast
- It does not cover Cyprus; VIL (kg/m²) differs from our reflectivity/rain-rate field. It is the standard benchmark for DL-based nowcasting models (Earthformer, PreDiff etc.), so it is a reference when comparing with the literature.
- Because of the CPU-only + disk constraints we **do not take** it as training data. At most we could use a single VIL HDF5 file (a few GB) to try a DL baseline.

## Details
- S3 bucket sizes (listing on 2026-12-12): `data/vil` 14 files 147.3 GB; `ir069` 49.0 GB; `ir107` 48.9 GB; `vis` 774.7 GB; `lght` 1.7 GB; `data/processed/` on top.
- Format: HDF5, 49 frames per event (4 h / 5 min); VIL 384×384 pixels (1 km); catalogue `CATALOG.csv`.
- Tools: https://github.com/MIT-AI-Accelerator/eie-sevir (generator, tutorial).
- Access: `aws s3 ls --no-sign-request s3://sevir/data/vil/`.

## Open questions
- The total number of events (≈10–20 thousand) is given differently across sources; if needed, count it from CATALOG.csv.
