---
title: "RainNet pretrained Keras model (hydrogo/rainnet, Zenodo 3630429)"
link: "https://github.com/hydrogo/rainnet ; https://doi.org/10.5281/zenodo.3630429"
year: 2020
kind: library
tags: [pretrained, rainnet, keras, unet, dwd, zenodo]
relevance: 3
status: read
---

# RainNet pre-trained weights

## TL;DR
- Code: https://github.com/hydrogo/rainnet (MIT, Keras, last push 2021). Weights on Zenodo 3630429 (**CC BY 4.0**): `rainnet.h5` (376.7 MB, model+optimizer) and `rainnet_weights.h5` (125.6 MB, weights only).
- Trained on DWD RY (Germany, 1 km, 5 min, May–September 2006–2013), 4 frames → +5 min; applied recursively 12 times for 60 min.
- PyTorch port: https://github.com/fmidev/rainnet (MIT, FMI). Sample data RYDL Zenodo 3629951 (41.8 GB, CC BY 4.0 — does not fit on our 16 GB disk).

## What it means for cynowcast
- **EXP-ML2 (proposal)**: download `rainnet_weights.h5` (125 MB), read it with h5py and load it into the PyTorch port (without installing TF), or build the `rainnet.py` architecture with Keras 3 and call `load_weights`.
- Our CPU measurement (same architecture, torch, 6 threads): 0.92 s per 256x256 step, 60 min (12 steps) ≈11 s, ~0.84 GB RSS → comfortable in every radar cycle.
- Pre/post-processing: `x_in = ln(R_mm_per_5min + 0.01)`, apply `exp(y) - 0.01` to the output; edges must be a multiple of 32 (256 is OK).

## Details
```python
# hydrogo/rainnet README
from rainnet import rainnet
model = rainnet(); model.load_weights("rainnet_weights.h5")
```
- Written for Keras 2.2+ / h5py 2.8; layer names/legacy h5 compatibility in Keras 3 is not verified.
- Third-party copies on HF: `frnnfrns/rainnet-model` (`rainnet_FINAL4.weights.h5`, 376.7 MB; source/training unclear → don't use), `OneScience-Group/RainNet` (code only, `weight/` empty).

## Open questions
- Is the Keras→PyTorch weight mapping (conv kernel HWIO→OIHW) and the upsampling type (nearest) an exact match? Compare Keras/torch outputs on a DWD sample.
