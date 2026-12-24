---
title: "EUMETSAT Meteosat (MSG SEVIRI / MTG FCI+LI) and SAF precipitation products (H SAF, NWC SAF)"
link: "https://www.eumetsat.int/our-satellites/meteosat-series"
year: 2024
kind: dataset
tags: [satellite, geostationary, mtg, fci, lightning, h-saf, nwc-saf, convection-initiation]
relevance: 2
status: skimmed
---

# EUMETSAT MSG / MTG + SAF products

## TL;DR
- **Meteosat-12 (MTG-I1)** FCI L1c has been operational since 4 December 2024, full-disc **10 min** at 0°; LI (Lightning Imager) since 31 October 2024. MSG (Meteosat-10/11, SEVIRI) 15 min full-disc + 5 min Rapid Scan; parallel dissemination with MSG is planned until Q2 2027 (OSCAR).
- Precipitation products: **H SAF H60B** (SEVIRI IR + LEO MW blend, instantaneous rain rate, full disk, 15 min, ~3 km at nadir, ~30 min latency), **H63** (IODC disk), **H90** (IODC 1 h/24 h accumulation). NWC SAF **CRR / RDT / CI**, on the other hand, is a software package: national services produce them on their own computers.
- Licence: **not** Creative Commons; EUMETSAT Data Policy (last changed 25 November 2025). November 2025 policy: L1 SEVIRI/FCI/LI data with ≥1 h latency is free; data with <1 h latency depends on licence/conditions.

## What it means for cynowcast
- Cyprus (35N, 33E) is well seen both in the 0° disk (high zenith angle, ~4–5 km pixels) and in the IODC disk.
- The only source beyond radar range (cells coming from the sea, >250 km) and for **convective initiation**: cloud tops that cool 15–30 min before the radar sees anything. Phase 2+ idea: FCI 10.5 µm cooling rate + LI lightning → a "new cell is forming" warning.
- H60B/H63 rain rate is a coarse fallback field for radar gaps (the shadow behind the Beşparmak (Kyrenia) range, the sea); 15 min & ~3–5 km → not enough for onset verification.
- We **do not use** it in the MVP (CPU/disk/licence cost, latency 10–30 min). For archive history (event catalogue), IMERG is more practical.

## Details
- Access routes: EUMETSAT Data Store (https://data.eumetsat.int, EUMDAC CLI/`eumdac` Python, free EO Portal account), Data Tailor (subset/format conversion – to cut out and download the Cyprus box), EUMETCast (satellite/terrestrial broadcast, needs an antenna).
- H SAF products: registration + FTP via the H SAF site (https://hsaf.meteoam.it); the format change for H60B/H61B/H63/H90 had been postponed to 1 July 2025.
- NWC SAF (https://www.nwcsaf.org): GEO software (CRR = Convective Rainfall Rate, RDT-CW = Rapid Developing Thunderstorms, CI = Convection Initiation); supports MSG and MTG; running it needs NWP input + SEVIRI/FCI L1. pysteps-data has a CRR example (`saf_crri` importer, MSG4 Europe, 15 min).
- FCI channels: 16 channels, 0.5–1 km (VIS/HRV-like) and 2 km (IR) resolution at nadir.

## Open questions
- Current access / licence for ready-made **RDT/CRR** or MPE (Multi-Sensor Precipitation Estimate) products for Cyprus on the EUMETSAT Data Store has not been confirmed.
- The conditions for <1 h latency data in the November 2025 Data Policy PDF have not been fully read (is it free for a non-commercial project?).
- Which satellite runs the Rapid Scan (5 min) service, and the schedule for FCI RSS (2.5 min, MTG-I2/Meteosat-14) in the MTG era, need to be confirmed.
