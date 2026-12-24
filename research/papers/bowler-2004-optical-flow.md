---
title: "Development of a precipitation nowcasting algorithm based upon optical flow techniques"
link: "https://doi.org/10.1016/j.jhydrol.2003.11.011"
year: 2004
kind: paper
tags: [optical-flow, motion-estimation, gandolf, steps]
relevance: 2
status: skimmed
---

# Bowler, Pierce & Seed 2004 — Advection with optical flow

## TL;DR
- A new scheme for the Gandolf system that diagnoses the advection velocity of blocks in radar rainfall analyses using optical flow ideas.
- In cases of embedded convection and differential rain motion, it outperforms the existing Gandolf scheme and the component advection schemes.
- Cited as the first "local optical flow" method for nowcasting; the motion basis of STEPS (2006) and STEPS-BE.

## What it means for cynowcast
- Historical/conceptual background: pysteps does not include this algorithm directly; `lucaskanade` / `vet` / `darts` play the equivalent role.
- Differential motion (e.g. different flow on the two sides of a mountain) is expected in Cyprus → we should use a dense motion field instead of a single vector.

## Details
- J. Hydrology 288(1–2):74–91. Foresti & Seed (2014) note that Bowler's optical flow improves lifetime estimates compared with a single motion vector (it describes differential motion better).

## Open questions
- Full text not read (Elsevier paywall); block size and search window parameters are unknown.
