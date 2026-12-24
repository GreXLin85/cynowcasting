---
title: "GAMIC HDF5 radar volume format (ENIGMA / FROG / MURAN)"
link: "https://xradar.rtfd.io/en/latest/io.html#gamic-hdf5"
year: 2017
kind: dataset
tags: [file-format, hdf5, gamic, xradar, ingest]
relevance: 3
status: read
---

# GAMIC HDF5 (the actual format of the Cyprus DoM files)

## TL;DR
- The `LONGRANGE_*.h5` files that DoM publishes are **not ODIM_H5**; they use GAMIC's own HDF5 schema: `what/where/how` at the root + `scan0…scanN`; each scan has `what`, `how`, `ray_header` (compound dtype) and `moment_0…moment_12`.
- Raw data is `uint8/uint16` (format `UV8`/`UV16`); the physical value is decoded linearly from the `dyn_range_min`/`dyn_range_max` attributes; raw `0` = nodata.
- **xradar `engine="gamic"`** reads it directly and converts it to CfRadial2/FM301 sweeps (Zh→DBZH, UZh→DBTH, Vh→VRADH, Wh→WRADH, ZDR, PHIDP, KDP; SNRh is not in the mapping → it stays as `snrh`).

## What it means for cynowcast
- The ingest layer should be built on the xradar GAMIC backend; if ODIM is needed, it can be converted with `xradar.io.to_odim(dtree, filename)` (e.g. for pysteps/BALTRAD tools).
- Chunk per moment = whole sweep (gzip) → with HTTP range reads, one moment-sweep ≈ a few MB; only the needed sweep can be read without downloading the whole file.
- `ray_header.timestamp` (µs epoch) sets xradar's `time` coordinate → this is where the +2 hour error in LCA comes from (see `cyprus-dom-radars.md`).

## Details
- Observed structure (`/what/version='9'`):
  ```
  /what  {date:'2026-12-12T13:08:07.000Z', object:'PVOL', sets:8, sets_scheduled:'8', version:'9'}
  /where {lat, lon, height}
  /how   {azimuth_beam, elevation_beam, sdp_name, software:'FROG', template_name:'LONGRANGE', site_name:'LCA', ...}
  /scan0/what {product:'SCAN', scan_type:'PPI', descriptor_count:13}
  /scan0/how  {elevation, range, range_step, bin_count, ray_count, PRF, pulse_width_us, radar_wave_length,
               timestamp, nyquist_velocity, zdr_offset, phidp_offset, gas_attenuation, dbz0_h, ...}
  /scan0/ray_header  (azimuth_start, azimuth_stop, elevation_start, elevation_stop, timestamp[i8 µs], az_speed, ...)
  /scan0/moment_0 attrs {moment:'Zh', format:'UV16', dyn_range_min:-64, dyn_range_max:128, unit:'dBZ'}  shape (361, 2490)
  ```
- The encoding xradar decodes (LCA DBZH): `dtype=uint16, scale_factor=0.002929777 (=192/65535), add_offset=-64.00293, _FillValue=0`.
- Note: some attributes are stored as strings (`'0.016'`, `'44.5'`) — they must be converted to numbers.
- `ray_count=361` can occur (one ray repeated) → normalise to 360 with `reindex_coord=dict(angle=dict(start_angle=0, stop_angle=360, angle_res=1.0, direction=1))`.
- xradar 0.13 source: the `gamic_mapping` dictionary in `xradar/io/backends/gamic.py`; `GamicBackendEntrypoint` kwargs: `first_dim="auto"`, `reindex_coord=None`, `reindex_angle=False` (deprecated), `fix_second_angle=False`, `site_as_coords=True`.
- Low-level alternative in wradlib: `wradlib.io.read_gamic_hdf5(filename, *, wanted_elevations=None, wanted_moments=None)` (returns a dict).
- Py-ART: `pyart.aux_io.read_gamic`.

## Open questions
- Whether UV8/UV16 decoding uses `(raw-1)` or `raw` (the GAMIC documentation is not public); compare the xradar scaling with wradlib `read_gamic_hdf5` results on one file.
- The difference between `Zh` and `UZh` (Doppler clutter filter + `noise_threshold=0.4 dB`?) — draw a map of the difference between the two moments on a dry day.
