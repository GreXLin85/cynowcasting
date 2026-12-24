---
title: "Dark Sky — next-hour precipitation (\"down-to-the-minute\" rain forecast)"
link: "https://jackadam.github.io/2011/how-dark-sky-works"
year: 2011
kind: ux
tags: [next-hour, optical-flow, push-notification, consumer-app, extrapolation]
relevance: 2
status: read
---

# Dark Sky next-hour

## TL;DR
- An iOS app that started with a 2011 Kickstarter (~$40k); it cleaned data from NOAA's 140+ radars, derived a motion field with OpenCV optical flow, and showed "rain starts in X minutes / will last Y minutes" up to ~1 hour ahead.
- A small neural network trained with FANN for noise (ground clutter, bird/insect migration): catches 90–95% of noise blobs (the author's claim). Overall accuracy figures were never published.
- Apple bought it in 2020; its features moved into Apple Weather (see `apple-weather-next-hour.md`).

## What it means for cynowcast
- The direct ancestor of our product idea: a single point, minute resolution, a text sentence + mini chart. **To copy:** a single sentence like "Light rain starting in 12 min, stopping 20 min later"; push notification ("rain starting soon") — added in 2012 (MacRumors, 2012-08-14).
- **Technical idea to copy:** continuous backtesting — move old radar images forward and compare them with the latest observation to measure, dynamically, the predictability horizon at that moment and in that area. For us: in each cycle, compare the nowcast made at t-30 min with the observation at t and produce a "confidence" score (see `research/papers/verification-metrics.md`).
- Instead of a neural-net clutter filter, the classic pysteps/wradlib filters are enough for us at first; but a similar "blob classifier" could be considered later for sea clutter (the Girne (Kyrenia) coast).

## Details
- Data: NOAA NEXRAD (the article notes that starting from the "RIDGE" colour images is easy).
- Motion: OpenCV optical flow, a few frames; the result is encoded as a 3-channel image (R = x speed, B = y speed, G = intensity change).
- Extrapolation: on the device GPU; details are "secret sauce". Assumption: over short periods, rain bands move roughly linearly.
- Horizon: "minutes, sometimes an hour or more"; the author says it "will never forecast 6 hours ahead".
- Communicating uncertainty: (in the 2011 article) only a statement that predictability varies with time and place; how probability is shown in the UI was not verified in this source.
- Sources: Grossman blog mirror (link above); Apple transition page https://support.apple.com/102594 ; MacRumors push notification news https://www.macrumors.com/2012/08/14/dark-sky-weather-app-adds-push-notifications-of-imminent-rain/

## Open questions
- How Dark Sky showed probability/intensity in later years (2015 Dark Sky 5, API) (e.g. "60% chance" bars) was not verified in this session.
- The Dark Sky API's `minutely` block (precipIntensity, precipProbability, 60 minutes) is known from memory, not verified; the API shut down in 2023.
