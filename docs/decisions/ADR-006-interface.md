# ADR-006: The interface is one screen, one sentence

> **Decision:** A single-page interface answers the question with one sentence and a 60 min bar chart; the map and details are collapsible.
>
> **Status:** accepted · Evidence: [screenshots](../screenshots/)

## Why?
- The user has one question: "Will it rain here in the next hour, and when?"
- Dark Sky, Apple Weather and Yr answer this question with one sentence and a minute-by-minute chart.
- Uncertainty bands in charts are often misread. Ranges in text ("10–20 min") are understood better.

## Trade-offs
- The main screen has no mm/h numbers and no uncertainty band. The map is secondary.
- Only our own engine is shown; there is no forecast beyond 60 min.
- Girne (Kyrenia) has no minute-level ground observations. User reports are not enough to train a model.

<details>
<summary>Details</summary>

**Related:** [next-hour-precip-patterns](../../research/ux/next-hour-precip-patterns.md), [minimal-ui-principles](../../research/ux/minimal-ui-principles.md), [uncertainty-communication](../../research/ux/uncertainty-communication.md), [precip-color-palettes](../../research/ux/precip-color-palettes.md), [microcopy-tr](../../research/ux/microcopy-tr.md), [basemap-maplibre](../../research/ux/basemap-maplibre.md)

### Context
The user has one question: "Will it rain here in the next hour, and when?" Dark Sky, Apple Weather and Yr answer this question with one sentence and a minute-by-minute chart. Research shows two things: uncertainty bands in charts are often misread, and ranges in text ("10–20 min") are understood better.

### Decision details
- **Next.js 16 (App Router) + React 19**, single page. No chart library; inline SVG is used. System font, at most 480 px wide, light and dark theme.
- **Hierarchy:**
  1. Location + data age ("Radar 9 dk önce" ("Radar 9 min ago"))
  2. **One sentence** ("Yağmur 10–20 dk içinde başlıyor" ("Rain starts in 10–20 min"))
  3. 60 min bar chart (12 bars of 5 min; height = intensity band, opacity = probability)
  4. Collapsible "Radar haritası" ("Radar map") (MapLibre + OpenFreeMap, Turkish labels)
  5. Collapsible "Ayrıntılar" ("Details") (confidence, last observation, the radar that sees this point and its beam height, method)
- **Three states were designed separately:**
  - **rain now/coming**: sentence and chart
  - **no rain**: "Önümüzdeki 1 saat yağmur yok" ("No rain in the next hour") and an empty chart axis
  - **no/old data**: grey box, "Bu, yağmur olmadığı anlamına gelmez." ("This does not mean there is no rain.") If the data is older than 25 min, a warning colour is shown; if older than 40 min, no forecast is shown.
- **Colour:** blue only for rain. A 4-step blue ramp (#93C5FD → #1E3A8A) for drizzle/light/moderate/heavy. No observation = grey pattern.
- **Location:** default Girne. "Konumumu kullan" ("Use my location") (geolocation), a preset place list (Northern Cyprus + southern cities), and selection by tapping the map. The last choice is kept in localStorage.
- Refresh without interaction: every 60 s and when returning to the tab.

### Rejected
- mm/h numbers on the main screen: meaningless to the user; bands are used instead.
- Uncertainty band in the chart: high risk of misreading; uncertainty is given as a range in the sentence and as opacity.
- Map-first design (RainViewer style): does not answer the question directly; the map is secondary.
- Tailwind/UI kit: an unnecessary dependency for 3 components.

### Evidence
Screenshots are in `docs/screenshots/`, taken with Playwright from the production build (`pnpm build && pnpm start`):
- `10-mobile-rain.png`: rain coming (synthetic product)
- `11-mobile-stale.png`: data 33 min old, warning colour
- `12-mobile-nodata-dark.png`: no data, dark theme
- `13-desktop-live-map.png`: live data, map and details open
- `14-mobile-live-map.png`: live data, map

Synthetic products are made with `experiments/make_demo_products.py`; `experiments/demo_api.sh` switches the API to a scenario.

Later fixes:
- The "no data" area is now drawn with cross-hatching, because on the positron basemap the sea is also grey, and plain grey was confused with "the radar can't see here".
- The raster is drawn with `nearest` sampling (1 km pixels stay honest).
- The repeated sentence in the no-data state was removed.

### Addendum: only our own engine
- The interface shows only the results of the cynowcast engine; no external service or model (NWP) forecast is shown (user decision).
- An Open-Meteo-based "Sonraki saatler" ("Next hours") row for beyond 60 min was tried and removed the same day.

### Addendum: user rain reports
- Girne has no ground observations at minute resolution. The user reports conditions with the "Şu an hava nasıl? Bildir" ("What's the weather like now? Report") button below the chart:
  - "yağmur yok" ("no rain")
  - "yağıyor" ("raining") (çisenti / hafif / orta / sağanak — drizzle / light / moderate / heavy shower)
  - "başladı / durdu" ("started / stopped") (şimdi, ~5…~60 dk önce, bilmiyorum — now, ~5…~60 min ago, don't know)
  - "hafifledi, şiddetlendi, diniyor" ("eased, intensified, stopping")
- Location: the device location if permitted, otherwise the selected place. A "Geri al" ("Undo") option is available for 12 s.
- Uses: verification and tuning — start/stop timing error, false alarms and misses for Girne. The number of reports is not enough to train a model.
- Screenshot: `docs/experiments/fig/ui_bildirim.png`.

### Addendum: lightning line and accuracy page
- Lightning information is an **observation** (MTG LI, last 30 min), not an external forecast → it fits the "only our own engine" rule.
  If there is lightning within 40 km, a single line "⚡ Çevrede şimşek var" ("⚡ Lightning nearby") is shown below the heading; it does not change the rain probability (EXP-012).
- `/isabet` ("accuracy") page: the outcome of warnings against independent ground observations ("tuttu / tutmadı / kanıt yok" ("hit / miss / no evidence")) and a live verification summary.
  Not added to the main screen; linked from inside "Ayrıntılar" ("Details").

</details>
