---
title: "BALTRAD Advanced Weather Radar Networking (+ BALTRAD toolbox QI_TOTAL quality-based compositing)"
link: "https://doi.org/10.5334/jors.193"
year: 2018
kind: paper
tags: [compositing, quality-index, odim, baltrad, qc-chain]
relevance: 2
status: skimmed
---

# Michelson et al. 2018 — BALTRAD and QCOMP

## TL;DR
- Michelson, Henja, Ernes, Haase et al.; J. Open Research Software 6:12. An open-source radar networking/processing system based on ODIM_H5 (Baltic region); its toolbox provides a QC chain + composite.
- BALTRAD cookbook "Quality-based compositing: QCOMP" (https://baltrad.github.io/cookbook/cookbook_QCOMP): QC algorithms are chained to produce **QI_TOTAL**. In the composite, QI_TOTAL is the **primary criterion** for pixel selection; if QI is equal, a traditional criterion is used (nearest radar, value closest to the ground, PMAX, MAX).
- A **multiplicative** QI model is recommended for the composite; weights are in an XML file.

## What it means for cynowcast
- A proven template for QC chain design and ODIM `how/task` naming. We will not install BALTRAD (heavy C/Java), but we build the same logic with wradlib: clutter → beam blockage → attenuation → range/broadening → overshooting probability → QI_TOTAL → composite.

## Details
- QCOMP chain and ODIM `how/task` names:
  | Step | Algorithm | how/task |
  |---|---|---|
  | 1 | hac-increment | – |
  | 2 | ropo (FMI anomaly detection) | `fi.fmi.ropo.detector.classification` |
  | 3 | hac-filter (hit-accumulation clutter) | `eu.opera.odyssey.hac` |
  | 4 | beamb (beam blockage analysis+correction) | `se.smhi.detector.beamblockage` |
  | 5 | radvol-att (attenuation) | `pl.imgw.radvolqc.att` |
  | 6 | radvol-broad (range/pulse-volume) | `pl.imgw.radvolqc.broad` |
  | 7 | poo (probability of overshooting) | `se.smhi.detector.poo` |
  | 8 | qi_total | `pl.imgw.detector.qi_total` |
  | optional | distance (in composite) | `se.smhi.composite.distance.radar` |
- Command: `odc_toolbox -i in -o out -q hac-increment,ropo,hac-filter,beamb,radvol-att,radvol-broad,poo,qi_total`.

## Open questions
- The full text of the JORS paper was not read (the server did not respond); system architecture details are missing.
- The "poo" (probability of overshooting) logic fits Cyprus PFO→Girne (Kyrenia) very well; the algorithm details should be read.
