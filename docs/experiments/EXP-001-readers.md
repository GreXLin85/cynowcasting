# EXP-001: Which reader reads the radar files correctly, fast and with little memory?

> **Answer:** Our own h5py reader gives exactly the same values as xradar. It is also the fastest and uses the least memory, so we chose it.
> Decision: [ADR-001](../decisions/ADR-001-ingest-and-reading.md) · Code: `experiments/exp001_readers.py`, `experiments/inspect_odim.py`

## What we tried

The Cyprus radars write their files in [GAMIC HDF5](../glossary.md) format. We compared three readers on the same file: our own h5py code, xradar and wradlib. We measured the time, the peak memory and the largest difference from xradar.

## Result: our own reader is the fastest, the values are the same

| Reader | Time | Memory | Max. difference |
|---|---|---|---|
| own h5py (`ingest/gamic.py`) | **0.18 s** | **112 MB** | 0.0000 |
| xradar 0.13 (`open_gamic_datatree`) | 1.39 s | 187 MB | reference |
| wradlib 2.9.8 (`read_gamic_hdf5`) | 0.50 s | 257 MB | 0.0000 |

## Limitations

- Measured on a single scan (scan0 Zh) of a single volume.
- The internal clock of the LCA file is in local time but labelled "Z" (+2 h). The time must be taken from the file name.
- The files have no RHOHV, and PHIDP is only 8-bit.

<details>
<summary>Method and full results</summary>

### Setup

LONGRANGE_LCA volume (~35 MB, 8 scans). Read: scan0 Zh. Measured: wall time, peak RSS and the maximum absolute difference from xradar (including the NaN mask).

### Findings / pitfalls

- Value decoding: `v = dyn_min + (raw−1)·(dyn_max−dyn_min)/(2^bits−2)`; `raw==0` → undetect.
- Rays do not start at 0°. Compared without sorting, the masks don't match → `argsort(azimuth)`.
- The LCA `what/date` field is in local time but labelled "Z" (+2 h). **Time = file name.**
- No RHOHV; PHIDP is 8-bit. Moments: Zh, UZh, ZDR, KDP, PHIDP, SNRh, Vh, Wh, …
- h5py attributes must be read inside the `with` block (reading after the file closes raises an error).

</details>
