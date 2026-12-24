---
title: "Aurora: A Foundation Model for the Earth System (microsoft/aurora)"
link: "https://huggingface.co/microsoft/aurora ; https://doi.org/10.1038/s41586-025-09005-y"
year: 2025
kind: library
tags: [foundation-model, global, medium-range, pretrained]
relevance: 1
status: skimmed
---

# Aurora (Microsoft, Bodnar et al. 2025, Nature)

## TL;DR
- A global foundation model for atmosphere/chemistry/waves/cyclones; weights on HF under the **MIT** license.
- Global medium-range forecasts (steps of hours to days); no radar-scale (1 km, minutes) nowcasting task.

## What it means for cynowcast
- It **adds nothing** to a 0–60 min point nowcast, and it is large for a CPU. We avoid it. At most it could help indirectly, as an hourly environmental regime feature (e.g. wind direction, CAPE) — and free NWP (ICON/GFS) is already simpler for that.

## Details
- Code: https://github.com/microsoft/aurora.

## Open questions
- None.
