---
title: "Lightning data options: MTG LI (free), Blitzortung, WWLLN, commercial networks"
link: "https://www.blitzortung.org/en/contact.php"
year: 2026
kind: dataset
tags: [lightning, mtg-li, blitzortung, wwlln, convection, free]
relevance: 2
status: researched
---

# Lightning sources

## TL;DR
- **MTG LI (EUMETSAT, free, in use):**
  - 10 min accumulation, ~6 min latency, cropped to the grid and collected every 5 min (`cynowcast-eumetsat`).
  - Fully covers Cyprus; needs parallax correction.
  - See [EXP-011](../../docs/experiments/EXP-011-mtg-satellite.md).
- **Blitzortung:**
  - According to the official page, real-time and archive data may be used in external projects that are non-commercial and serve the general interest of the participants.
  - In practice there is no public API. Access to raw data is given after you set up a registered station that sends data to the network (forum). The maps are public.
  - Setting up our own receiver (~€300 kit) would give us access and increase network density in the Eastern Mediterranean.
- **WWLLN:** academic access by agreement and delayed; not free in real time.
- **Commercial** (Vaisala GLD360, EUCLID, Nowcast): paid.

## What it means for cynowcast
- MTG LI is enough for now and free. It adds nothing in winter cases (EXP-012); it will be re-evaluated for summer convection.
- Blitzortung's ground-based location accuracy (a few km) is better than LI, and its latency is seconds. If summer data shows LI is valuable, it could be considered as a second step.
