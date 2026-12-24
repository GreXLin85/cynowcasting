---
title: "Met Office nowcasting (STEPS, PLUVIA, DGMR collaboration)"
link: "https://www.metoffice.gov.uk/research/weather/space-applications-and-nowcasting/nowcasting"
year: 2026
kind: project
tags: [nowcast, steps, deep-learning, dgmr, operational]
relevance: 1
status: skimmed
---

# Met Office nowcast

## TL;DR
- The Met Office nowcasting team focuses on the 0–2 hour scale (WMO definition 0–6 h). 2019 datasheet: the UK nowcast rainfall product is **2 km, 15 min steps, up to T+6 h**.
- New system **PLUVIA**: a framework that supports several nowcast models, such as Lagrangian persistence and the STEPS ensemble (2025 presentation, KIT indico).
- **DGMR** with DeepMind (Ravuri et al., Nature 597, 2021): 1 km/5 min radar, the last 20 min to the next 90 min; >50 Met Office meteorologists chose it as first preference in 89% of cases.

## What it means for cynowcast
- DGMR's "forecaster preference" evaluation is an important lesson: alongside scores like CSI/FSS, **human evaluation** (blurry extrapolation vs sharp but wrong) measures product quality differently. For us: a "doğru muydu?" ("was it right?") feedback button for real users in Girne (Kyrenia).
- DGMR is not practical on CPU (GPU training/inference) → out of our scope; but it supports why an ensemble is needed against pysteps' blurring deterministic output.
- 15 min tile latency (Met Office data page: "updated every 15 minutes with a 15 minute delay") → even at national services latency is around 10–15 min; our target is <2 min processing after the radar file arrives.

## Details
- Datasheet: https://acct.metoffice.gov.uk/binaries/content/assets/metofficegovuk/pdf/data/nowcasting-datasheet_2019.pdf (2018–2019 period; may be out of date).
- PLUVIA presentation: https://indico.kit.edu/event/4015/contributions/20626/attachments/9448/15978/KNorman_PrePEP.pdf
- DGMR blog: https://deepmind.google/blog/article/nowcasting ; paper DOI 10.1038/s41586-021-03854-z.

## Open questions
- Which system the Met Office app's rain map forecast comes from (STEPS? PLUVIA?) has not been verified.
- Does the Met Office app have a "next hour" text/notification feature?
