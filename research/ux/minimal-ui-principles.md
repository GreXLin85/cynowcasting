---
title: "Minimal UI/UX principles: NN/g heuristics, Laws of UX, Refactoring UI, Material 3 / Apple HIG, WCAG, Tufte, Dieter Rams"
link:
  - "https://www.nngroup.com/articles/aesthetic-minimalist-design/"
  - "https://www.nngroup.com/articles/progressive-disclosure/"
  - "https://www.nngroup.com/articles/ten-usability-heuristics/"
  - "https://lawsofux.com/"
  - "https://www.refactoringui.com/"
  - "https://rjseymour66.github.io/webdev/refactoring-ui/"
  - "https://m3.material.io/styles/typography/type-scale-tokens"
  - "https://developer.android.com/reference/kotlin/androidx/compose/material3/Typography"
  - "https://developer.apple.com/design/human-interface-guidelines/typography"
  - "https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html"
  - "https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast"
  - "https://cloudscape.design/patterns/general/timestamps/"
  - "https://www.vitsoe.com/us/about/good-design"
  - "https://www.edwardtufte.com/book/the-visual-display-of-quantitative-information/"
year: 2026
kind: ux
tags: [minimalism, heuristics, typography, spacing, contrast, progressive-disclosure, data-freshness]
relevance: 3
status: skimmed
---

# Minimal UI principles → actionable rules

## TL;DR
- Minimalism = **signal-to-noise ratio**, not an "empty look" (NN/g heuristic #8). The screen holds only the elements that answer the single question; everything else is one tap away (progressive disclosure).
- Hierarchy is built first with **color and weight**, then with size; 2 font weights, 3 text gray tones and a spacing scale based on 4/8 px are enough (Refactoring UI).
- Accessibility baseline: text ≥ 4.5:1, large text (≥24 px or ≥18.66 px bold) ≥ 3:1, graphic elements ≥ 3:1 (WCAG 1.4.3 / 1.4.11); touch target ≥ 44 px.

## What it means for cynowcast
- One screen, one question: "Önümüzdeki 60 dk yağmur var mı?" ("Will it rain in the next 60 min?") → **the headline sentence is the largest element on the screen**; the chart is second; the map, mm/h values, radar source and confidence details are the third layer (expandable panel / bottom sheet).
- Hick's Law: **zero choices** on the main screen (changing location is the only secondary control). Jakob's Law: copy the Dark Sky/Apple pattern (see `next-hour-precip-patterns.md`).
- Data freshness is always visible but quiet: "Radar: 4 dk önce" ("Radar: 4 min ago"; relative) + the absolute time on tap ("13:52 taraması", "13:52 scan").
- Linked component: web/ design tokens (Tailwind config or CSS variables).

## Details

### NN/g
- **#8 Aesthetic and minimalist design**: "Interfaces should not contain information that is irrelevant or rarely needed. Every extra unit of information competes with the relevant units." Minimalist ≠ trend; the goal is to reduce noise and emphasize the necessary information. Caution: deleting a *necessary* element is also a mistake (e.g. data time, coverage warning).
- **#1 Visibility of system status** → data freshness/radar status must always be visible.
- **Progressive disclosure**: core on the first screen, advanced on a secondary screen. "Showing something in the initial display says that it is important" → everything we show on the main screen is a claim of importance.

### Laws of UX (lawsofux.com)
| Law | Rule | cynowcast application |
|---|---|---|
| Hick | Decision time grows with the number of options | No menu/tabs on the main screen |
| Jakob | Users expect it to work like other apps | Dark Sky-style "sentence + 60 min chart" |
| Fitts | Targets should be large and close | Change-location button ≥ 44×44 px, in the thumb zone |
| Miller | ~7±2 items | ≤ 5 information units on screen (headline, subline, chart, freshness, location) |
| Doherty | < 400 ms response | Cached last forecast instantly; no skeleton, old data + "güncelleniyor" ("updating") |
| Von Restorff | What differs is remembered | A single accent color (blue) only for rain |
| Tesler | Complexity doesn't vanish, it moves | Uncertainty is computed in the engine; reduce it to one sentence in the UI |
| Peak-End | The end of an experience is remembered | Notifications should not end with a false alarm; a "rain is over" confirmation |
| Aesthetic-Usability | Beautiful = perceived as usable | Clean typography raises trust, but it doesn't replace accuracy |

### Refactoring UI (Wathan & Schoger)
- Spacing scale (px): **4, 8, 12, 16, 24, 32, 48, 64, 96** — at least ~25% difference between consecutive values. "Start with too much white space."
- Type scale (px): **12, 14, 16, 18, 20, 24, 30, 36, 48, 60, 72** (hand-picked, not proportional).
- Line length 45–75 characters; line height ~1.5 for short lines, ~1.1 for large headings.
- Hierarchy: size + weight + color together; **2 weights** (400/600) are enough. De-emphasize secondary information with a lighter color/smaller size, not with a thin weight.
- Gray: 8–10 tones, no pure black. Color should not convey state on its own; pair it with an icon/text.
- In label-value pairs, de-emphasize the label and bring the value forward ("20 dk" large, "sonra başlar" ("starts after") small).

### Material 3 / Apple HIG typography
- M3 baseline: Display L 57/64, Headline L 32/40, Title L 22/28, Body L 16/24, Body M 14/20, Label S 11/16 (verified against the Compose Typography reference: 57/64, 32/40).
- Apple HIG: body 17 pt, min. ~11 pt; Dynamic Type → use `rem` on the web, don't break the user's text size.
- **tabular-nums** for numbers (`font-variant-numeric: tabular-nums`) → counting-down minutes don't jump.
- Suggested font: Inter / system-ui (full Turkish glyphs: ğ, ş, ı, İ). `<html lang="tr">` is required (so CSS `text-transform: uppercase` handles i→İ correctly).

### WCAG 2.2
- 1.4.3: text 4.5:1; large text (18 pt ≈ 24 px, or 14 pt ≈ 18.66 px bold) 3:1. No rounding (4.499 fails).
- 1.4.11: meaningful chart elements (bars and data marks, but not grid lines) 3:1 against the adjacent color.
- 1.4.1: information is not conveyed by color alone → intensity through **height**, **color** and a **label**.
- 2.5.8 (AA) target ≥ 24×24 CSS px; Apple/Material recommend 44/48 px.
- 2.3.3 / `prefers-reduced-motion`: the radar animation can be static by default.

### Data freshness (timestamp)
- Cloudscape (AWS): **relative** for recent times ("4 dk önce", "4 min ago"), with the absolute time accessible (tooltip/secondary). Relative time **must update live** (once a minute), or it lies.
- Thresholds: radar scan interval ~10 min → 0–15 min "fresh" (gray), 15–30 min "delayed" (amber + text), > 30 min "tahmin sunulamıyor" ("forecast unavailable") (see `microcopy-tr.md`).

### Tufte & Rams
- Tufte data-ink: most of the ink in a chart should be data → no frame, no vertical grid, only 3 horizontal category lines (very light gray, 1 px), no axis title (the labels speak for themselves), no 3D/shadow/gradient.
- Dieter Rams "Weniger, aber besser" ("Less, but better"): good design is *understandable*, *honest* (doesn't promise more than the product is → no false precision: "10–20 dk" instead of "14 dk"), *unobtrusive*, *as little design as possible*.

## Open questions
- Should the map be on the main screen or in the second layer? Minimalism says the second layer, but "where is the rain coming from" could raise trust → A/B.
- Relative vs absolute time preference has not been tested with Turkish users ("20 dk sonra" ("in 20 min") vs "14:25'te" ("at 14:25")).
- The Apple HIG and M3 pages are JS-rendered; values were taken from secondary sources and the Compose reference.
