---
title: "SmaAt-UNet (HansBambel/SmaAt-UNet)"
link: "https://github.com/HansBambel/SmaAt-UNet"
year: 2021
kind: library
tags: [unet, attention, small-model, pytorch, no-pretrained]
relevance: 2
status: read
---

# SmaAt-UNet code

## TL;DR
- PyTorch + Lightning, 4.1M parameters; active (last push 2026-12-11), 297★; the GitHub license field is **empty** (license unclear).
- **No public pre-trained weights**; the KNMI dataset is requested from the authors by email (NL-50 4 GB, NL-20 16.5 GB). HF `OneScience-Group/SmaAtUNet` is also code only (empty `weight/`).
- In 2026 the HSS calculation was fixed (old HSS × 2).

## What it means for cynowcast
- Not usable for zero-shot; an architecture reference for **training from scratch / on little data on CPU** (EXP-ML4). Since the license is unclear, it is safer to rewrite the architecture in our own code.

## Details
- Input is 12 frames as channels, output is +30 min; 288x288. Install with `uv sync --frozen`.

## Open questions
- License status (could ask the author).
