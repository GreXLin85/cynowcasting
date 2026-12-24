---
title: "Accessible precipitation color palettes: NWS radar ramp, Sherman et al. 2024 (cmweather), Crameri et al. 2020, Stauffer et al. 2015 (HCL), dark mode"
link:
  - "https://doi.org/10.1175/BAMS-D-23-0056.1"
  - "https://arm.gov/research/highlights/1332"
  - "https://github.com/openradar/cmweather"
  - "https://doi.org/10.1038/s41467-020-19160-7"
  - "https://doi.org/10.1175/BAMS-D-13-00155.1"
  - "https://hclwizard.org/why-hcl/"
  - "https://colorspace.r-forge.r-project.org/articles/endrainbow.html"
  - "https://m3.material.io/styles/color/system/overview"
  - "https://developer.apple.com/design/human-interface-guidelines/dark-mode"
  - "https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast"
year: 2024
kind: ux
tags: [color, colormap, accessibility, cvd, dark-mode, radar]
relevance: 3
status: skimmed
---

# Precipitation color palettes

## TL;DR
- The classic NWS reflectivity ramp (green→yellow→red→purple) has **uneven gradients** and contains green/red at the same lightness → most colorblind people can't tell them apart (Sherman et al. 2024, BAMS). Rainbow palettes visually distort the data (Crameri et al. 2020).
- The fix: a **perceptually uniform** sequential palette with **monotonic lightness**; design it in HCL space (Stauffer et al. 2015). A single-hue blue (→ indigo/purple) ramp is CVD-safe because the information is in the lightness.
- In dark mode the ramp is **reversed**: on a light background "more intense = darker", on a dark background "more intense = brighter". Don't use a pure black background (use a dark gray like #0E1116).

## What it means for cynowcast
- The chart + map + notifications use **one palette** (Von Restorff: blue = rain, no blue anywhere else).
- Only 3 named levels are shown ("hafif"/"orta"/"kuvvetli", light/moderate/heavy) + a "çisenti" (drizzle) lower threshold; the continuous map ramp also sits on these 3 stops → a legend with 3 swatches.
- Intensity is encoded with **height, color and a label** (WCAG 1.4.1). Color is not the only carrier → the drizzle color may fall below 3:1.
- For the radar map layer, Jakob's Law (the green-yellow-red habit) conflicts with accessibility → we choose a **blue ramp**; this is a minimal product, not one for radar enthusiasts. If needed, a "classic radar colors" setting in the second layer.
- Linked component: web/ design tokens, MapLibre raster layer (`raster-opacity`, PNG coloring in the engine, or on the server side if `raster-color` is not supported).

## Details

### Sherman et al. (2024), BAMS 105 — "Effective Visualization of Radar Data for Users Impacted by CVD"
- ARM/Argonne + the radar community; CVD-friendly palettes for reflectivity, Doppler velocity and polarimetric variables; simulation with `colorspacious` / `viscm`; goals: near perceptual uniformity, meaningful color breaks, mostly linear lightness.
- Example: **ChaseSpectral** (reflectivity). It is in the Python package **cmweather** (`pip install cmweather`); we can sample colors from there and convert them to hex.
- Focus group: the new palettes were found more interpretable than the defaults.

### Crameri, Shephard & Heron (2020), Nature Communications 11:5444
- Rainbow and red-green palettes: uneven gradients → false boundaries; unreadable with CVD. Scientifically derived palettes (batlow, oslo, devon, etc., "Scientific colour maps") are recommended.

### Stauffer, Mayr, Dabernig & Zeileis (2015), BAMS 96(2):203–216
- In meteorological graphics, an RGB rainbow is almost always bad; with HCL-based sequential palettes the **region of maximum precipitation** is much easier to find (example with 120-hour total precipitation). Palettes can be generated with hclwizard.org.

### Suggested palette (WCAG contrasts computed with the relative luminance formula in Python)

**Light mode** (background `#FFFFFF`)
| Role | Hex | Contrast with background |
|---|---|---|
| Primary text | `#0F172A` | 17.9:1 |
| Secondary text | `#475569` | 7.6:1 |
| Tertiary text | `#64748B` | 4.8:1 |
| Guide line | `#E2E8F0` | 1.2:1 (decorative) |
| Drizzle (0.1–0.5 mm/h) | `#93C5FD` | 1.8:1 (backed up by height + label) |
| Light (0.5–2.5) | `#3B82F6` | 3.7:1 |
| Moderate (2.5–7.6) | `#1D4ED8` | 6.7:1 |
| Heavy (>7.6) | `#1E3A8A` | 10.4:1 |
| Very heavy (>50, map) | `#4C1D95` | 11.0:1 |
| Delay/warning | `#B45309` | 5.0:1 |
| No data / error | `#B91C1C` | 6.5:1 |

**Dark mode** (background `#0E1116`)
| Role | Hex | Contrast with background |
|---|---|---|
| Primary text | `#F1F5F9` | 17.3:1 |
| Secondary text | `#94A3B8` | 7.4:1 |
| Tertiary text | `#7C8AA0` | 5.4:1 (`#64748B` is 4.0 here → fails) |
| Guide line | `#1E293B` | 1.3:1 |
| Drizzle | `#1E40AF` | 2.2:1 |
| Light | `#3B82F6` | 5.1:1 |
| Moderate | `#60A5FA` | 7.4:1 |
| Heavy | `#BFDBFE` | 13.3:1 |
| Very heavy (map) | `#C7D2FE` → `#A5B4FC` | 12.7 / 9.5 |
| Delay/warning | `#FBBF24` | 11.3:1 |
| No data / error | `#F87171` | 6.8:1 |

- Contrast between neighboring levels is ~1.5–1.8:1 → bars side by side can be told apart, but the main distinction is **height + label**. In colorblindness simulation (deuteranopia/protanopia), the single-hue blue ramp is preserved through lightness; in tritanopia the blue shifts, but the lightness order is kept → still readable.
- Map radar layer: < 0.1 mm/h fully transparent; 0.1–0.5 at 40% opacity; above that 75% opacity (`raster-opacity` ≈ 0.75). Because the basemap is gray, blue stands out on its own.

### Dark mode rules
- Material: a dark gray surface, not pure black (`#121212` in M2); on dark backgrounds use **desaturated/lighter tints** of highly saturated colors (vibration, eye strain). Apple HIG: semantic color tokens; follow the system setting (`prefers-color-scheme`), a manual toggle is secondary.
- Tailwind/CSS: `--rain-1..4`, `--fg-1..3`, `--bg`, `--grid`, `--warn`, `--error` variables, redefined inside `@media (prefers-color-scheme: dark)`.

## Open questions
- Pull the real hex values of ChaseSpectral from cmweather and compare them with our blue ramp (for a radar-enthusiast mode).
- Is the drizzle level falling below 3:1 acceptable under 1.4.11? (The information is also given through height + text → probably yes, but note it in an audit.)
- Should the heavy threshold be 7.6 mm/h (AMS convention) or 10 mm/h (Pirate Weather)? Choose after looking at the distribution of Cyprus convective showers.
