---
title: "The CASA Nowcasting System"
link: "https://doi.org/10.1175/2011JTECHA1496.1"
year: 2011
kind: paper
tags: [darts, x-band, casa, fourier, motion-estimation, high-resolution]
relevance: 2
status: skimmed
---

# Ruzanski, Chandrasekar & Wang 2011 — CASA nowcasting (DARTS)

## TL;DR
- Fast nowcasting for the CASA X-band network (0.5 km, 1 min): motion via linear least squares in the Fourier domain (DARTS — Dynamic and Adaptive Radar Tracking of Storms); advection with a kernel-based method in the spatial domain.
- Reflectivity forecasts up to 10 min (for emergency managers) and 1–5 min (for radar steering). In the CASA 2009 IP1 experiment it **clearly beats persistence on CSI and MAE up to 10 min.**
- Limitation: a very short horizon; the small coverage area of an X-band network.

## What it means for cynowcast
- DARTS is in pysteps as `motion.darts`; the pysteps paper lists it with LK as a fast "<5 s" method. A natural candidate for X-band data like ours.
- But: the pysteps default DARTS gives only large-scale advection and needs 9 images → at a 9.3 min interval that means ~75 min of history; motion lags in fast-changing convection. Fewer images / parameter tuning should be tested.

## Details
- J. Atmos. Oceanic Technol. 28:640–655. PhD thesis: Ruzanski 2010, Colorado State (https://mountainscholar.org/items/f0f33296-c610-464a-865a-43931eb40af6).

## Open questions
- We do not have CASA's 1 min scan rate (ours is 9.3 min); how does DARTS's long-window Fourier estimate behave at low time resolution?
