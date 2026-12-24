---
title: "NowcastNet code & pretrained weights (Code Ocean capsule + mirrors)"
link: "https://doi.org/10.24433/CO.0832447.v1 (https://codeocean.com/capsule/3935105/tree/v1)"
year: 2023
kind: library
tags: [pretrained, nowcastnet, pytorch, paddle, physics-informed]
relevance: 2
status: skimmed
---

# NowcastNet weight sources

## TL;DR
- Original: Code Ocean capsule 3935105 (from the "Code availability" section of the Nature paper; code + pre-trained weights). The paper does not state a license.
- Mirrors: HF `VioletsOleander/nowcastnet-rewritten` → `rewritten_model.pt` 140.3 MB (the original state_dict with only the keys renamed; code https://github.com/VioletsOleander/nowcastnet-rewritten MIT); PaddleScience `nowcastnet_pretrained.pdparams` 140.2 MB (HTTP 200, 2026-12-12).
- 10 min step, 9 input frames, 18 output frames (3 hours), ~1 km.

## What it means for cynowcast
- The 10 min step is close to our ~9.3 min radar cycle → **the second zero-shot candidate that needs no interpolation** (after DGMR). It needs 90 min of history (10 scans).
- The weights are ~140 MB (≈35M float32) → it looks runnable on CPU at 256x256; time/RAM not measured.
- License uncertainty: OK for a research experiment; clarify before putting it in the product.

## Details
- `OneScience-Group/NowcastNet_Earth` (HF) is only reimplementation code; `weight/` is empty.

## Open questions
- Which data (US MRMS / China CMA) and which input size (512 vs 256) are the Code Ocean weights for? Read the capsule README (may need an account).
