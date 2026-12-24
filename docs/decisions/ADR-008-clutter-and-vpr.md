# ADR-008: Dynamic clutter map (clutter v2); speckle and VPR off

> **Decision:** In the composite we use a dynamic [clutter](../glossary.md) map (v2), rebuilt every day per radar and per scan; speckle and VPR are off.
>
> **Status:** accepted; superseded the fixed clutter map (v1) of [ADR-002](ADR-002-composite-and-qc.md), v1 stays as a fallback · Evidence: [EXP-015](../experiments/EXP-015-clutter-and-vpr.md)

## Why?
- The largest clutter is sea echo west of Paphos (7–15 dBZ). v1, with its ≥15 dBZ threshold, did not catch it.
- v2 reduced the mean echo area by 9%; station scores did not change.
- Speckle lost hits in Girne (Kyrenia). VPR raised false alarms in the north from 96 to 112.

## Trade-offs
- We gave up VPR's gain in the Troodos (CSI 0.26 → 0.31).
- The daily map uses ~2 min of CPU and at most 1.2 GB of RAM.
- Speckle and regional VPR will be tested again once 20+ rainy days have built up.

<details>
<summary>Details</summary>

### Context
Ground verification ([EXP-014](../experiments/EXP-014-ground-verification.md)) showed that the forecast is limited by what the radar sees at that moment. The largest clutter in the composite is the sea echo west of Paphos; the v1 map did not catch this echo (≥15 dBZ threshold, while this echo is 7–15 dBZ).

### Parameters
- `ENGINE["clutter_v"] = 2`: the composite uses a dynamic vertical-continuity mask per radar and per scan (`qc/clutter.py: build_map_v2`, `data/cache/clutter_v2.npz`).
  - The map is rebuilt every day at 03:30 UTC from the last 7 days: `cynowcast-clutter.timer`.
  - If there is no map, it falls back to v1.
- `ENGINE["speckle"] = False`: even the light version lost hits in Girne.
- `ENGINE["vpr"] = False`: CSI 0.26 → 0.31 in the Troodos, but false alarms 96 → 112 in the north (rain shadow). The code is ready (`qc/vpr.py`, `Options(vpr=True)`).
- Composite options come from one place: `composite/series.engine_options()`.
  - The cache key changes only for non-default options (`_q2`, `_s`, `_v`), so the old cache stays valid.
  - Calibration (MFB) did not change: it still uses the default composite. At the southern AWS, v1 and v2 give the same result.

### Results
- Station scores did not change (SYNOP CSI 0.264 → 0.263, north 0.257 → 0.257). Mean echo area −9% (the false disc over the sea was removed).
- Cost: negligible per product; daily map ~2 min of CPU, at most 1.2 GB of RAM.
- Re-evaluation: once 20+ rainy days have built up, speckle and regional VPR will be tested again.

</details>
