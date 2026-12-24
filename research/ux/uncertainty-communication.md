---
title: "Communicating uncertainty in weather forecasts: Joslyn & Savelli, Morss et al., Gigerenzer et al., Padilla / hurricane cone, Vaughn et al."
link:
  - "https://doi.org/10.3389/fcomp.2020.590232"
  - "https://doi.org/10.1002/acp.2932"
  - "https://doi.org/10.1175/2008WAF2007088.1"
  - "https://doi.org/10.1111/j.1539-6924.2005.00608.x"
  - "https://link.springer.com/10.1186/s41235-017-0076-1"
  - "https://interactions.acm.org/archive/view/may-june-2022/understanding-uncertainty-on-a-map-is-harder-than-you-think"
  - "https://www.aoml.noaa.gov/general/lib/lib1/nhclib/Bibliographies/Cone%20of%20Uncertainty%20Literature%20Review_4_10_19%20%281%29%20%281%29.pdf"
  - "https://repository.library.noaa.gov/view/noaa/61161"
  - "https://meetingorganizer.copernicus.org/EMS2021/EMS2021-498.html"
year: 2021
kind: ux
tags: [uncertainty, predictive-interval, probability-of-precipitation, trust, risk-communication]
relevance: 3
status: skimmed
---

# Communicating uncertainty (non-expert users)

## TL;DR
- People **already assume uncertainty** in single-value forecasts (Morss et al. 2008) and prefer forecasts that state uncertainty openly; numerical uncertainty **raises trust and decision quality**, regardless of education level (Joslyn & LeClerc 2012; Joslyn & Savelli 2021).
- **A text range is misread less often than a chart range**: in Savelli & Joslyn 2013, 36% of those who saw a bracket chart took the lower/upper bounds for "night/day temperature"; when the same 80% interval was given **as text only**, ~94% read it correctly (deterministic construal error).
- Probabilities like "30% rain" are read differently **if the reference class is not stated** (30% of the area? 30% of the time?) (Gigerenzer et al. 2005). The hurricane cone lesson: the **edge** of an uncertainty shape is taken for a physical boundary.

## What it means for cynowcast
- **The main channel should be text, not the chart**: "Yağmur **10–20 dk** içinde başlıyor" ("Rain starts in **10–20 min**"; a range) > "14 dk sonra" ("in 14 min"; a point). The range width comes from the engine's ensemble/calibration (e.g. the p10–p90 of the onset time), not picked by hand.
- If a probability is shown, show it **with its reference class**: "Bu konumda, önümüzdeki 60 dk içinde yağmur olasılığı %30" ("30% chance of rain at this location within the next 60 min"). Probability only if it is calibrated (project document: "probability values only with sufficient calibration") — otherwise a verbal confidence level + the reason.
- In the chart, uncertainty should be **a separate channel** (not embedded inside the same color/shape): solid bar = expected (median) intensity; above the bar, a faded/dashed "possible upper bound" (p90). Its edge is a soft transition, not a hard line → avoid the cone's "boundary" misconception.
- Say what the chart **doesn't show** (like the Boone et al. 2018 cone label): in the detail panel, "Çubuk yüksekliği yağış şiddetidir, olasılık değil." ("Bar height is rain intensity, not probability.")
- Warning colors (yellow/orange/red) are not used for uncertainty (Fundel et al. 2019, in the Joslyn & Savelli review) → low confidence = gray/faded, not an alarm color.
- Linked experiment: EXP-? (ensemble size & calibration → reliability of the onset time range). Don't show percentages until the reliability diagram passes.

## Details

### Morss, Demuth & Lazo (2008), *Weather and Forecasting* 23(5):974–991
- An internet survey of the US public (n ≈ 1,500). Given a deterministic temperature forecast, most expected the actual value to fall **within a range**. A clear majority liked formats with uncertainty (range, probability); many preferred them to a single value.
- Interpretation of PoP (probability of precipitation) is mixed; people already add their own sense of "how uncertain" → giving a point forecast doesn't protect users, it only leaves the uncertainty uncontrolled.

### Savelli & Joslyn (2013), *Applied Cognitive Psychology* (doi 10.1002/acp.2932)
- An 80% predictive interval (lower/upper bound) is better than a single value: better at spotting unreliable forecasts, narrower expectation ranges, more decisive/accurate precaution decisions.
- Graphical bracket → 36% deterministic construal error; a key (legend), dashed lines and blurred bounds **did not reduce the error**. Text only → nearly zero error, with equal trust and decision quality.
- **Practical rule:** on the web, without support/training, give the range as text; the chart is only supporting.

### Joslyn & Savelli (2021), *Frontiers in Computer Science* 2:590232 (review)
- Numerical probability > verbal expressions ("likely" is read anywhere from 0.5 to 0.99 depending on the person; Wallsten 1986).
- Stating both sides, as in "70% rain **and 30% no rain**", reduced PoP misreading (Joslyn et al. 2009).
- Overlaying uncertainty on another variable with color (color-coded outlooks) confused even experts → **keep uncertainty separate**.
- Over-emphasizing the median draws attention away from uncertainty; don't use warning colors.
- Users learn the format as they use it (errors drop after the first try) → one consistent format, don't change it often.
- Inconsistency (the forecast jumping at every update) lowers trust (Burgeno & Joslyn 2020) → **hysteresis** in the UI: if the onset estimate moves within ±5 min, don't change the text.

### Gigerenzer et al. (2005), *Risk Analysis* 25(3):623–629
- "A 30% chance of rain tomorrow" was asked about in 5 cities; only in New York did most give the meteorological meaning. In Europe the dominant reading was "it will rain 30% of the day", then "on 30% of the area".
- Recommendation: **state the reference class** (which place, which time window, "at least a trace of rain").

### Hurricane cone lessons (Padilla et al.; Boone, Gunalp & Hegarty 2018; Ruginski et al. 2016)
- Size misconception (cone width = storm size) and boundary misconception (edge = limit of impact). A sharp edge is the element that draws attention.
- The label NHC added, "the width says nothing about the size of the storm", reduced the misconception. Ensemble/spaghetti displays were misread less than the cone, but they have a "the line passes over me" effect.
- cynowcast: **don't draw** an uncertainty cone/contour on the map; show the radar forecast frames as they are, and give the uncertainty in the text.

### Vaughn, Sherman-Morris, Brown & Gutter (2024), *Meteorological Applications* 31(3) e2205
- Perceived accuracy and **consistency** are positively related to trust. Most don't count a forecast as wrong if the rain fell **near** them (spatial tolerance).
- Some participants took PoP for intensity/amount/duration → don't give probability and intensity in the same visual channel.
- Very detailed apps lack trust disclaimers → state the low-confidence situation openly.

### Suggested uncertainty ladder (synthesis)
| Engine state | Text | Chart |
|---|---|---|
| High confidence, narrow range (≤10 min) | "Yağmur 10–15 dk içinde başlıyor" ("Rain starts in 10–15 min") | Solid bars |
| Medium confidence, wide range | "Yağmur 10–30 dk içinde başlayabilir" ("Rain may start in 10–30 min") | Solid median + faded p90 |
| Low probability (calibrated) | "Yağmur olasılığı düşük (%20)" ("Low chance of rain (20%)") | Very faded bar, label "olası" ("possible") |
| Coverage/data problem | "Tahmin sunulamıyor" ("Forecast unavailable") + reason | Chart hidden, gray placeholder |

## Open questions
- Difference in trust/decisions for Turkish users between the range format ("10–20 dk") and "yaklaşık 15 dk" ("about 15 min") → a small survey/A-B test.
- Does a p90 "ghost" bar in the chart lead to deterministic construal error (thinking there are two separate rains)? The Savelli & Joslyn finding says it is risky → until tested, a text range + a single bar series is safer for v1.
- No published user study was found specific to nowcasting (minute scale, onset time ranges); the literature is about temperature/PoP/hurricanes.
- The Morss 2008 sample size and percentages were not verified from the full text (only the abstract was read).
