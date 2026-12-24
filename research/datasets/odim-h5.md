---
title: "OPERA Data Information Model for HDF5 (ODIM_H5) v2.4"
link: "https://www.eumetnet.eu/wp-content/uploads/2021/07/ODIM_H5_v2.4.pdf"
year: 2021
kind: dataset
tags: [file-format, hdf5, odim, opera, quality-index]
relevance: 2
status: skimmed
---

# ODIM_H5 v2.4 (EUMETNET OPERA)

## TL;DR
- The European radar data exchange standard: `/what /where /how` metadata groups inside HDF5 + `/datasetN/dataN/data` binary arrays + optional `qualityN` groups. Current version **2.4 (1 July 2021)**, `/Conventions = "ODIM_H5/V2_4"`. Authors: Michelson, Lewandowski, Szewczykowski, Beekhuis et al.
- Physical value: `quantity_value = offset + gain × raw_value`; `nodata` = never scanned, `undetect` = scanned but below threshold (both always float attributes).
- **The Cyprus DoM files are GAMIC, not ODIM** (see `gamic-hdf5.md`); we need ODIM only as a conversion/archive format and as the QI convention.

## What it means for cynowcast
- If we write our own processed polar/composite products (QC'd DBZH + QI) to ODIM, we are compatible with BALTRAD, pysteps `import_odim_hdf5` (guaranteed only for OPERA/DPC composites) and xradar. xradar: `xradar.io.to_odim(dtree, filename, source=None, optional_how=False, compression='gzip', compression_opts=6)`.
- The `qualityN` group + `how/task` naming (e.g. `se.smhi.detector.beamblockage`) is a ready template for a QI-based composite (see `michelson-2018-baltrad.md`).

## Details
- Required nodes for a polar volume (Table 19): `/what/{object=PVOL, version, date (YYYYMMDD), time (HHmmss), source}`, `/where/{lon, lat, height}` (antenna centre, m ASL), `/datasetN/what/{product=SCAN, startdate, starttime, enddate, endtime}`, `/datasetN/where/{elangle, a1gate, nbins, rstart, rscale, nrays}`, `/datasetN/dataN/what/{quantity, gain, offset, nodata, undetect}`.
- `/what/source`: a comma-separated `TYP:VALUE` list; **NOD** is required for a single radar, **ORG** for a composite; v2.4 added the **WIGOS** type (e.g. Cyprus `WIGOS:0-196-0-17608`).
- Object types: PVOL, CVOL, SCAN, RAY, AZIM, ELEV, IMAGE, COMP, XSEC, VP, PIC. A single scan cannot be a PVOL (it must be a SCAN).
- Product codes: SCAN, PPI, CAPPI, **PCAPPI**, ETOP, EBASE, MAX, RR, VIL, SURF, COMP …
- Quantities (Table 16, selection): `TH/TV` (raw total reflectivity), `DBZH/DBZV` (corrected), `ZDR`, `RHOHV`, `PHIDP` (deg), `KDP` (deg/km), `SQI` (threshold in how), `CCORH` (clutter correction dB), `CPA`, `VRADH`, `WRADH`, `RATE` (mm/h), `ACRR` (mm), `HGHT`, `QIND` (quality indicator per OPERA II), `CLASS`.
- `how` calibration fields: `zcalH/zcalV` (dB), `zdrcal`, `antgainH`, `beamwH`, `frequency`, `NI`, `radconstH` …; in v2.4 some `how` attributes became mandatory and a minimum vertical profile (VP) specification was added.
- GAMIC → ODIM mapping (xradar): Zh→DBZH, UZh→DBTH (TH in ODIM), Vh→VRADH, Wh→WRADH.

## Open questions
- Is the data DoM publishes via WIS2 also GAMIC, or converted to ODIM? (The WIS2 record only says "HDF5 [experimental]".)
