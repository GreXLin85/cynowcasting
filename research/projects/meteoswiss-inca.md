---
title: "MeteoSwiss INCA-CH nowcasting system"
link: "https://opendatadocs.meteoswiss.ch/e-forecast-data/e1-short-term-forecast-data"
year: 2026
kind: project
tags: [nowcast, nwp-blending, operational, open-data, seamless]
relevance: 2
status: skimmed
---

# MeteoSwiss INCA-CH

## TL;DR
- Operational analysis+nowcast system: 1 km grid, Switzerland + neighbouring area, 0–6 hour horizon; a blend of observations (radar, AWS, satellite, lightning) + extrapolation + NWP (ICON-CH1-EPS) (MeteoSwiss: "radar, automatic surface measurements, satellite and lightning observations are combined in real time with NWP").
- Open data (NetCDF, EPSG:21781): `RP` (radar-based total precipitation), `NT` (precipitation type), `PN` (snow) — **5 min time step, updated every 5 min**; `TT/TD/TG` 60 min step, 10 min updates. Data "on request"; sample files on GitHub/Zenodo (https://zenodo.org/records/6470725).
- Single member (deterministic); a new-generation nowcasting system is expected ~2027–2028 (opendatadocs).

## What it means for cynowcast
- **Architecture lesson:** blend pure radar extrapolation into NWP with a weight that shifts over time (the core of INCA). We may not need blending at our 0–60 min horizon; but a light blend with ICON/ECMWF when extrapolation skill drops at 45–60 min could be an experiment (EXP candidate).
- **Correction with AWS:** INCA corrects its analysis with station observations → for us, radar QPE bias correction with Cyprus DoM 10-min AWS rainfall (Nicosia (Lefkoşa), Mammari ~20 km) is the same idea.
- MeteoSwiss is a partner in developing pysteps (Pulkkinen et al., GMD 2019); but it has not been verified that pysteps is part of INCA.

## Details
- MeteoSwiss German product page: a new forecast every 10 min, 0–6 h, 10 or 60 min output depending on the parameter; some parameters are extended to ~28–33 hours with an ICON-CH1-EPS blend (https://www.meteoschweiz.admin.ch/service-und-publikationen/service/wetter-und-klimaprodukte/wetterprognosen.html).
- opendatadocs says "every 5–10 minutes" and "up to a maximum of six hours ahead, combining observed, extrapolated, and predicted data".
- The MeteoSwiss app shows a "local precipitation forecast" and a radar animation forecast (general knowledge; the source of the in-app product was not verified in this session).

## Open questions
- Whether the minute/5-min local rain chart in the MeteoSwiss app is INCA or a separate radar nowcast (e.g. "NowPrecip").
- Whether the app shows uncertainty (probability bands).
