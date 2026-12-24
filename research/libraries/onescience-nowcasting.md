---
title: "OneScience-Group nowcasting model packages on Hugging Face (RainNet, SmaAtUNet, Earthformer, NowcastNet_Earth)"
link: "https://huggingface.co/OneScience-Group"
year: 2026
kind: library
tags: [huggingface, reimplementation, no-weights]
relevance: 1
status: read
---

# OneScience HF packages (no weights)

## TL;DR
- `OneScience-Group/RainNet`, `/SmaAtUNet`, `/Earthformer`, `/NowcastNet_Earth` (updated 2026-12-02; Apache-2.0): PyTorch reimplementations + fake-data/train/inference scripts.
- **None of them has weights** (`weight/.gitkeep`); the RainNet card says "DWD RY weights will be uploaded later".
- The RainNet port gives a verified parameter count of 31,380,613 (the same as our torch port).

## What it means for cynowcast
- A note against the "there are nowcasting models on HF" misconception: these repos are **useless** for zero-shot; they are only clean PyTorch reference code. The `modelscope`/`onescience` pip indexes are Chinese mirrors → we don't add them as dependencies.

## Details
- 2026-12-12 HF scan: in a "nowcasting" search, the only meaningful, documented, general-purpose radar weights are `openclimatefix/dgmr*` and `VioletsOleander/nowcastnet-rewritten`.

## Open questions
- None.
