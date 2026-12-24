---
title: "Turkish microcopy: precipitation states, intensity words, uncertainty and no-data states"
link:
  - "https://github.com/Pirate-Weather/translations"
  - "https://mgm.gov.tr/site/yardim1.aspx?=HadSid"
  - "https://glossary.ametsoc.org/wiki/Rain"
  - "https://doi.org/10.3389/fcomp.2020.590232"
  - "https://doi.org/10.1111/j.1539-6924.2005.00608.x"
  - "https://support.google.com/websearch/answer/12033863?hl=en"
  - "https://www.nngroup.com/articles/ten-usability-heuristics/"
year: 2026
kind: ux
tags: [microcopy, turkish, i18n, states, notifications]
relevance: 3
status: read
---

# Turkish microcopy (state machine)

## TL;DR
- Dark Sky/Pirate Weather's 5 sentence structures (`for-hour`, `starting-in`, `stopping-in`, `starting-then-stopping-later`, `stopping-then-starting-later`) + our 3 extra states (data delayed, forecast unavailable, low confidence) = **8 states** cover the whole screen.
- Intensity words: **"çisenti" (drizzle) / "hafif" (light) / "orta" (moderate) / "kuvvetli" (heavy) / "çok kuvvetli" (very heavy)** ("kuvvetli" is established in MGM's language; "şiddetli" (severe) is reserved in MGM for 76–100 mm/12 hours → don't use it).
- Turkish suffix harmony trap: "14:25'te / 14:30'da / 14:40'ta" ("at 14:25 / 14:30 / 14:40") needs a dynamic suffix → use **patterns that need no suffix**: "~14:25 civarı" ("around ~14:25"), "10–20 dk içinde" ("within 10–20 min"), "Başlangıç ~14:25" ("Start ~14:25").

## What it means for cynowcast
- The engine produces a list of events → the UI maps it to a single **state** + parameters (start range, end range, intensity, confidence, data age); each state has a template of one headline + one subline.
- Project rule (proje-tanitimi-v0.2): "Missing observations are never shown as if there were no rain" → "no rain" and "we don't know" are never shown with the same visual/text.
- The range text rests on the Savelli & Joslyn finding (a text range is misread less often than a chart); a probability only if it is calibrated and **with its reference class** (Gigerenzer 2005).

## Details

### Intensity thresholds and words
| Word | mm/h | Source |
|---|---|---|
| (don't show) | < 0.1 | radar noise/virga; Pirate "possible" < 0.02 |
| "çisenti" / "çok hafif" (drizzle / very light) | 0.1–0.5 | Pirate very-light 0.02–0.4 |
| "hafif" (light) | 0.5–2.5 | AMS light < 2.5; Pirate light 0.4–2.5 |
| "orta" (moderate) | 2.5–7.6 | AMS moderate 2.5–7.6 (Pirate medium 2.5–10) |
| "kuvvetli" (heavy) | 7.6–50 | AMS heavy > 7.6 |
| "çok kuvvetli (sağanak)" (very heavy (downpour)) | > 50 | "violent" > 50 |
- MGM's light/moderate/heavy/very heavy/severe/extreme classes are **12-hour totals** (1–5, 6–20, 21–50, 51–75, 76–100, >100 mm) → they don't apply directly to mm/h; we take only the **word choice** from them (the public knows these words from MGM warnings).
- In the headline, intensity is the event's **peak** value; if an event we call "hafif yağmur" ("light rain") has a 1 min moderate peak, say only the peak intensity rather than "hafif, kısa süre orta" ("light, briefly moderate") (simplicity) — the details are in the chart.

### Formatting rules
- Number ranges: en dash, no spaces: `10–20 dk`. The unit abbreviation is `dk` (min; no period, established in UIs), hours `sa` (h). 24-hour time `14:25`.
- Approximation: `~14:25` or "14:25 civarı" ("around 14:25"; needs no suffix). "yaklaşık" ("approximately") is long → use it in the subline.
- Relative time: "4 dk önce" ("4 min ago"), "az önce" ("just now"; < 1 min), "1 sa önce" ("1 h ago"). Re-render once a minute.
- Capitals: if CSS `text-transform` is used, `<html lang="tr">` is required (i→İ, ı→I); in JS, `toLocaleUpperCase('tr-TR')`.
- No full stop at the end of sentences (headlines), and none in sublines either — consistent.
- Minute rounding: the ends of start/end ranges are rounded to 5 (the radar scans every ~10 min; "13 dk" is false precision).
- Hysteresis: if the new forecast overlaps the previous range, don't change the text (Burgeno & Joslyn 2020: inconsistency lowers trust).

### States (headline · subline)
| # | State | Headline (H1) | Subline |
|---|---|---|---|
| 1 | Dry, 60 min | **Önümüzdeki 1 saat yağmur yok** ("No rain for the next hour") | Radar 4 dk önce güncellendi ("Radar updated 4 min ago") |
| 1b | Dry, but a cell nearby beyond 60 min (optional) | **Önümüzdeki 1 saat yağmur yok** | Batıda yağış var, saat sonrasına uzanabilir ("Rain to the west, may arrive after the hour") |
| 2 | Starting | **Yağmur 10–20 dk içinde başlıyor** ("Rain starts in 10–20 min") | Hafif · 20–30 dk sürer ("Light · lasts 20–30 min") |
| 2b | Starting, ends beyond 60 min | **Yağmur 10–20 dk içinde başlıyor** | Orta · en az 1 saat sürer ("Moderate · lasts at least 1 hour") |
| 3 | Raining, stopping | **Yağmur 15–25 dk içinde diniyor** ("Rain stops in 15–25 min") | Şu an hafif yağmur ("Light rain now") |
| 3b | Raining, continuing | **Yağmur en az 1 saat sürecek** ("Rain will last at least 1 hour") | Şu an orta, giderek kuvvetleniyor ("Moderate now, getting heavier") |
| 4 | Starting then stopping | **Kısa bir yağmur geliyor** ("A short shower is coming") | Başlangıç ~14:25 · 10–15 dk sürer · hafif ("Start ~14:25 · lasts 10–15 min · light") |
| 5 | Stopping then starting again (intermittent) | **Aralıklı yağmur** ("Intermittent rain") | 10 dk içinde diner, 14:50 civarı yeniden başlar ("Stops within 10 min, starts again around 14:50") |
| 6 | Drizzle / low probability | **Hafif çisenti olabilir** ("Light drizzle possible") | Önemli bir yağmur beklenmiyor ("No significant rain expected") |
| 7 | Low confidence (limited coverage, fast-developing cell) | **Yağmur olabilir, tahmin belirsiz** ("Rain possible, forecast uncertain") | Bu bölgede radar görüşü kısıtlı ("Radar view is limited in this area") |
| 8 | Data delayed (15–30 min) | (last forecast, faded) + badge **Veri 22 dk gecikmeli** ("Data 22 min late") | Tahmin güncel olmayabilir ("Forecast may be out of date") |
| 9 | No data / radar off (> 30 min) | **Tahmin sunulamıyor** ("Forecast unavailable") | Radar verisi 40 dk'dır alınamıyor. Bu, yağmur olmadığı anlamına gelmez ("No radar data for 40 min. This does not mean there is no rain") |
| 10 | Location out of coverage | **Bu konum için tahmin yok** ("No forecast for this location") | Konum radar menzili dışında ("Location is outside radar range") |
| 11 | Loading (first launch, no cache) | **Radar verisi alınıyor…** ("Fetching radar data…") | — |

- Probability (only when calibrated): "Yağmur olasılığı %30" ("Chance of rain 30%") + subline "bu konumda, önümüzdeki 60 dk içinde" ("at this location, within the next 60 min") (reference class). Optional Joslyn technique: "%30 yağmur, %70 kuru" ("30% rain, 70% dry").
- Chart axis labels: `Şimdi` (Now) · `15` · `30` · `45` · `60 dk`; Y guides: `hafif` · `orta` · `kuvvetli` (lowercase, on the right).
- Detail panel headings: "Nasıl hesaplanıyor?" ("How is it calculated?"), "Veri kaynağı" ("Data source"), "Güven" ("Confidence"). Explanation: "Çubuk yüksekliği yağış şiddetini gösterir, olasılığı değil." ("Bar height shows rain intensity, not probability.")

### Notification texts (Web Push/Telegram)
- Start: "☔ 15 dk içinde hafif yağmur — Girne" ("☔ Light rain within 15 min — Girne (Kyrenia)") → if we don't want emoji: "Girne: 10–20 dk içinde hafif yağmur" ("Girne: light rain within 10–20 min")
- End: "Girne: yağmur 10 dk içinde diniyor" ("Girne: rain stops within 10 min")
- Cancel/update: "Girne: beklenen yağmur artık görünmüyor" ("Girne: the expected rain no longer shows")
- At most 1 start + 1 update per event (project: "repeated alerts are limited").

### Phrases to avoid
- "Yağmur yağmayacak" ("It will not rain"; a claim of certainty) → "yağmur yok/beklenmiyor" ("no rain / not expected").
- "%0" ("0%") → never; "beklenmiyor" ("not expected").
- "Şiddetli" ("severe"; a separate official MGM threshold), "fırtına" ("storm"; suggests wind), "sel" ("flood"; we are not a warning system).
- "Hata" ("Error"), "Error 503" → the cause + the effect in the user's language.
- False precision: "13 dk sonra" ("in 13 min"), "1.7 mm/sa" ("1.7 mm/h").

## Open questions
- "dk" vs "dakika" ("min" vs "minutes"): "dk" on narrow screens — readability for Turkish users was assumed to be good, not verified.
- Is "çisenti" common in Cypriot Turkish? Alternatives "hafif serpinti" / "çiseleme" → ask local users.
- "diniyor" vs "duruyor" vs "kesiliyor" (all "stopping") — "dinmek" is the most natural for rain; test it.
- When will the calibrated probability be ready? Until then, states 6/7 stay verbal.
