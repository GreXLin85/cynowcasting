---
title: "DeepMind DGMR TF-Hub model snapshots (UK, 256x256 & 1536x1280)"
link: "https://github.com/google-deepmind/deepmind-research/tree/master/nowcasting ; gs://dm-nowcasting-example-data/tfhub_snapshots/"
year: 2021
kind: library
tags: [pretrained, dgmr, tensorflow, tf-hub, uk, gan, ensemble]
relevance: 3
status: read
---

# DGMR official pre-trained model (TF-Hub snapshot)

## TL;DR
- The **official, fully trained UK weights** of DeepMind's Nature 2021 DGMR model; two static-shape exports in the GCS bucket `dm-nowcasting-example-data`: `tfhub_snapshots/256x256/` and `tfhub_snapshots/1536x1280/`.
- License: the notebook is Apache-2.0, the **model snapshots are CC BY 4.0** (attribution is enough, commercial use allowed).
- Size (GCS listing of 2026-12-12): 256x256 `variables.data` 516.6 MB + `saved_model.pb` 6.8 MB; 1536x1280 526.2 MB.

## What it means for cynowcast
- **The primary weight source for EXP-ML1.** A 256x256 km (1 km) crop centered on Girne (Kyrenia) fits our composite area; the 1536x1280 export is unnecessary (it needs ≥24 GB RAM).
- In our environment of 6 cores / ~4 GB free RAM: our measurement of the PyTorch-equivalent generator is ~19 s per sample, ~0.9 GB RSS; with the TF graph + 517 MB of variables we expect 1.5–2.5 GB RSS (to be verified). 8–10 members per cycle is realistic.
- Download: `gsutil cp -r gs://dm-nowcasting-example-data/tfhub_snapshots/256x256 .` or public HTTPS (`https://storage.googleapis.com/dm-nowcasting-example-data/tfhub_snapshots/256x256/...`). ~525 MB of disk.

## Details
- Usage (taken verbatim from the official notebook's `predict()` function):
```python
import tensorflow as tf, tensorflow_hub
module = tensorflow_hub.load("<local>/256x256").signatures["default"]  # legacy TF1 module
x = tf.maximum(input_frames, 0.)                      # (4,256,256,1) mm/h
x = tf.tile(x[None], [n, 1, 1, 1, 1])
_, sig = module.structured_input_signature
z = tf.random.normal((n, sig["z"].shape[1]))
out = module(**{"z": z, "labels$onehot": tf.ones((n, 1)),
                "labels$cond_frames": x})["default"]  # (n,22,256,256,1): 4 inputs + 18 forecasts
pred = tf.maximum(out[:, 4:], 0.)                     # 5..90 min, 5 min step
```
- Input: 4 frames, 5 min apart, mm/h; the training data is quantized to 1/32 mm/h with a 128 mm/h cap.
- The notebook was tested with TF 2.5 / tensorflow_hub 0.12; Python 3.12 needs TF ≥2.16 → loading the legacy TF1 hub module with a newer TF is **not verified**.
- The bucket also has `pseudocode.zip` (13.7 KB) and the UK dataset (TFRecord).

## Open questions
- Does `hub.load` work on TF 2.16+/Py3.12? If not: a separate Py3.10 venv or a `saved_model.pb` → ONNX conversion.
- Quality of the 9.3 min → 5 min time interpolation.
