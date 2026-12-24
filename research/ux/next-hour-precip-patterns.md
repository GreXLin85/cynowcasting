---
title: "Next-hour precipitation interface patterns: Dark Sky, Apple Weather, Carrot, Buienradar, Yr, RainViewer, Google, Merry Sky / Pirate Weather"
link:
  - "https://nightingaledvs.com/dark-sky-weather-data-viz/"
  - "https://www.fastcompany.com/90830240/the-lessons-apple-weather-should-have-learned-from-dark-sky"
  - "https://leancrew.com/all-this/2014/01/the-new-dark-sky/"
  - "https://support.apple.com/en-am/102594"
  - "https://discussions.apple.com/thread/253617354"
  - "https://github.com/Pirate-Weather/translations"
  - "https://docs.pirateweather.net/en/latest/API/data-blocks/"
  - "https://michigan.it.umich.edu/news/2024/06/17/tech-tip-merry-sky"
  - "https://developers.google.com/maps/documentation/weather/minute-forecast"
  - "https://support.google.com/websearch/answer/12033863?hl=en"
  - "https://www.yr.no/en/forecast/graph/59.410,9.073"
  - "https://hjelp.yr.no/hc/en-us/articles/209295525"
  - "https://www.buienradar.nl/nederland/neerslag/buienradar"
  - "https://rainviewer.com/blog/welcome-to-rainviewer-2.html"
  - "https://www.rainviewer.com/guide/tutorial-ios-weather-summary.html"
  - "https://tidbits.com/?p=17745"
year: 2026
kind: ux
tags: [next-hour, minutely, precipitation-chart, microcopy, dark-sky, competitor-analysis]
relevance: 3
status: skimmed
---

# Next-hour precipitation UI patterns

## TL;DR
- The industry standard has **two parts**: (1) a one-sentence text summary ("Light rain starting in 12 min.") + (2) an area/bar chart with a horizontal 0–60 min time axis and a vertical axis that is **categorical, not mm/h** (light / medium / heavy guide lines). Dark Sky invented it; Apple, Carrot, Merry Sky and RainViewer copied it.
- The "no precipitation" state is shown either by **hiding the chart** (Google, Carrot) or with a flat line + the text "No precipitation for the next hour". If the forecast is "too uncertain", Google **doesn't show** the nowcast at all.
- Most products show uncertainty either not at all or implicitly (Dark Sky: the chart "wobbles"; Apple: users **confuse** whether bar height is probability or intensity). So the market has no open, clear language for uncertainty; an opportunity for cynowcast.

## What it means for cynowcast
- **We take:** the text summary + 60 min chart pair (Jakob's Law: users recognize this pattern). 3 categorical guides on the vertical axis: *"hafif" / "orta" / "kuvvetli"* (light / moderate / heavy); mm/h numbers only in the detail (tooltip) layer.
- **We take:** the Pirate Weather/Dark Sky 5-sentence template (below) → the skeleton of the Turkish microcopy (see `microcopy-tr.md`).
- **We take:** Google's "if uncertain, don't show" principle, but **instead of silently hiding**, we say "tahmin sunulamıyor" ("forecast unavailable") openly (project document: "Missing observations are never shown as if there were no rain").
- **We don't take:** Apple's unlabeled-axis bars (users think height is probability → Apple Community complaints). Every guide line will be labeled.
- **We don't take:** uncertainty through animation (the Dark Sky "wobble") — not discoverable, an accessibility problem (prefers-reduced-motion).
- Linked component: web/ main screen "headline + chart"; the event list the engine produces (start/end/intensity/restart).

## Details

### Dark Sky (2012–2023, shut down on iOS on 1 January 2023)
- **One sentence** for the location at the top of the screen, in the style of "Light rain starting in 12 min, stopping 25 min later." In the 2014 redesign, "precipitation graph as a focus, paired with a text description of upcoming precipitation" (Dr. Drang).
- Chart: 0→60 min horizontal; the vertical axis has three horizontal guide lines **light / medium / heavy** (Nightingale: "replace precise forecast distributions of rainfall and snowfall with rough categories"). A blue area chart, with the blue darkening as intensity rises.
- Uncertainty: the edge of the area chart "wobbles" with animation; the more it wobbles, the more uncertain (Fast Company). Effective, but an unexplained code.
- Time marks: "Now, 10 min, 20 min, … 60 min" — **relative minutes**, not clock time.

### Pirate Weather / Merry Sky (Dark Sky API clone)
- `minutely` block: 61 points, each with `precipIntensity` (mm/h, SI), `precipProbability` (0–1), `precipIntensityError` (std. deviation), `precipType`.
- Summary sentence grammar (translations repo) — **exactly 5 structures**:
  1. `for-hour` (e.g. "Clear for the hour.")
  2. `starting-in` TYPE, DURATION
  3. `stopping-in` TYPE, DURATION
  4. `starting-then-stopping-later` TYPE, D1, D2
  5. `stopping-then-starting-later` TYPE, D1, D2
- Intensity thresholds (rain, mm/h, approximate): **very-light 0.02–0.4, light 0.4–2.5, medium 2.5–10, heavy >10**. If <0.02 mm/h or probability <25%, "possible-X" ("Possible light rain").
- Merry Sky: a Dark Sky-looking website, "focus on precipitation timelines" (UMich tech tip). A one-to-one reference on the Next.js side.

### Apple Weather (iOS 14+ / after the Dark Sky acquisition)
- "Next-Hour Precipitation": minute-by-minute chart + map + notifications (Apple Support 102594). Headline text in the pattern of "Rain starting in 10 min", "Light rain stopping in 20 min".
- Bar chart with three zones on the vertical axis (light/medium/heavy) — but the **labels are very faint / missing**; on Apple Community users debate whether height is *chance or intensity* → **the unlabeled axis leads to misreading**.
- An App Store review: "it would be nice if light vs heavy rain were shown with a paler or more saturated blue" → a request for double coding with color + height.

### Carrot Weather
- When there is precipitation, the next-hour chart replaces the main illustration; with no precipitation the chart is **not shown** (TidBITS). The Live Activity starts automatically with a notification ~15 min before rain (Premium Ultra).
- Lesson: showing the chart **conditionally** simplifies the screen.

### Google
- The nowcast in Search shows only the start and end of **the next continuous precipitation event**, in local time; if there is no precipitation or the "forecast is too uncertain", the nowcast section doesn't appear at all.
- Weather API `forecast.minutes`: a 6-hour window, with `probability` (0–100), `qpf` and an `intensity` enum in segments: *mid-light, light, mid-moderate, moderate, mid-heavy, heavy* (6 levels); **no** text summary.

### Yr (NRK + MET Norway)
- Radar-based nowcast, **90 min**, updated every 7.5 min. Text in 30 min windows: "Next 30 minutes: no precipitation", "30–60 min: …". Chart "Now … 90 min" in 15 min steps; there is a Table/Graph toggle. For points out of coverage or behind mountains, the nowcast is **not shown**, and this is stated.
- Lesson: **windowed text** ("first 30 min / next 30 min") naturally pulls uncertainty down to a coarse resolution.

### Buienradar / Weerplaza (NL)
- "Buiengrafiek": 2–3 hours, an area chart in 5 min steps; the legend is verbal, **Licht → Zwaar** (light → heavy); the radar map scale is in mm/u (0.1, 3, 10, 30, >30). The page warns that "the formation/disappearance of showers cannot be taken into account" — the limitation is written openly.

### RainViewer
- On the iOS summary screen, a minute-by-minute intensity chart during precipitation; a dynamic chart in the Live Activity. Free: 30 min–1 hour nowcast, paid: 2 hours. Alerts: a point or a 5/10/20/30/50 km radius.

### Common design rules (synthesis)
| Element | Common practice | cynowcast decision |
|---|---|---|
| Headline | One sentence, relative minutes | One sentence, **minute ranges** + clock time as secondary |
| Chart type | Blue area/bars, 1 min resolution | 5 min bars (radar scans every ~10 min; 1 min is false precision) or a smooth area |
| Y axis | light/medium/heavy guides | "hafif"/"orta"/"kuvvetli" (light/moderate/heavy), labeled |
| X axis | Now, 10, 20…60 min | "Şimdi · 15 · 30 · 45 · 60 dk" ("Now · 15 · 30 · 45 · 60 min") |
| No precipitation | Chart hidden / flat line | Flat baseline + one sentence; chart collapsed |
| Uncertainty | None / implicit | Range in the text + a faded "possible" band in the chart |
| No data | Hide (Google, Yr) | An explicit "tahmin sunulamıyor" ("forecast unavailable") state |

## Open questions
- What does Apple's bar height officially encode (intensity or probability-weighted intensity)? Apple doesn't document it; there are only community comments.
- Dark Sky's original in/h thresholds could not be verified from archived documents; the Pirate Weather thresholds carry a "may change" note.
- 1 min vs 5 min bar resolution: with a ~10 min radar scan interval, do 1 min bars give a false sense of precision? → user testing.
- Measure the difference in clarity/trust between Yr's 30 min windowed text and Dark Sky's per-minute text.
