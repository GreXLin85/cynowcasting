---
title: "Prithvi WxC 1.0 (2.3B) weather & climate foundation model"
link: "https://huggingface.co/ibm-nasa-geospatial/Prithvi-WxC-1.0-2300M ; https://arxiv.org/abs/2409.13598"
year: 2024
kind: library
tags: [foundation-model, merra-2, global, pretrained]
relevance: 1
status: skimmed
---

# Prithvi WxC (NASA/IBM)

## TL;DR
- 2.3 billion parameters, pre-trained with masked reconstruction + forecasting on 160 MERRA-2 variables (reanalysis, ~0.5° grid); license CDLA-Permissive-2.0.
- Input spacing −3/−6/−9/−12 hours, lead 0/6/12/24 hours; downstream tasks: downscaling, gravity waves.

## What it means for cynowcast
- Its time/space scale is 2–3 orders of magnitude away from nowcasting; 2.3B parameters don't fit in our ~4 GB of RAM. **We avoid it.**

## Details
- Code: https://github.com/NASA-IMPACT/Prithvi-WxC.

## Open questions
- None.
