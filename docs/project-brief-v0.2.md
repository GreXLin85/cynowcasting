> The project's first introduction document. For today's structure, see the [README](../README.md) and the [architecture](architecture.md).

PROJECT BRIEF / v0.2

cynowcast

A location-based, short-range rainfall forecasting system

cynowcast is a weather system that aims to use data from the existing weather radars in Cyprus to forecast when rain will start in and around Girne (Kyrenia), how long it will last, when it will end and how heavy it may be.

## Project goal

Instead of traditional hourly weather forecasts, to offer minute-by-minute rainfall forecasts focused on the next 60 minutes for the location the user picks. The system updates its forecast as new radar data arrives and notifies the user of meaningful changes.

## Information the system provides

| **Feature**                | **Description**                                                         |
|----------------------------|-------------------------------------------------------------------------|
| **Rain onset**             | The time range in which rain is expected to reach the location.         |
| **Rain duration and end**  | How long the rain may last and the expected end time.                   |
| **Rain intensity**         | The estimated rain rate (mm/hour) and how it changes over time.         |
| **Recurring rain**         | The chance of rain starting again during intermittent showers.          |
| **Radar view**             | Past radar images and the forecast movement of the rain.                |
| **Confidence and data quality** | Observation time, radar coverage and forecast uncertainty.         |

## Example use

The user picks the location of their home. The system offers a forecast such as "Yağmur 10–20 dakika içinde başlayabilir ve yaklaşık 15–25 dakika sürebilir" ("Rain may start within 10–20 minutes and may last about 15–25 minutes"). This example is illustrative and is not a real forecast.

# How does the system work?

## Data sources

The system is designed to use the raw HDF5 volumes from the Cyprus Department of Meteorology's Larnaca (Rizoelia) and Paphos (Nata) radars. Girne is within the nominal range of both radars; the radars' scan interval of about 10 minutes sets the observational update rate of the forecast. \[1–3\]

| **Source**                                 | **Role in the system**                                                                  |
|--------------------------------------------|-----------------------------------------------------------------------------------------|
| **Larnaca and Paphos radars**              | The location and reflectivity of rain, and the available radar quality information.     |
| **Digital elevation model (DEM)**          | Computing how the Beşparmak (Kyrenia) Mountains and other high ground affect the radar's view. |
| **Local rain sensor (optional)**           | Measuring the actual rain at the surface and comparing it with the forecasts.           |
| **Satellite and atmospheric model (optional)** | Additional information on cloud development and atmospheric motion.                 |

## Turning data into a forecast

The radar volumes are transferred to a common coordinate system. Effects such as interference, ground echoes, signal attenuation and terrain blockage are assessed by quality control. Reflectivity values are converted to mm/hour with a suitable rainfall conversion model; the two radars' observations are merged based on time and quality information.

Optical flow algorithms compute the motion of rain areas from consecutive rainfall maps. Nowcasting methods such as PySTEPS predict the future positions of these areas. When probabilistic models are used, several possible scenarios can be produced; probability values can be presented reliably only with enough calibration. \[4–5\]

The forecast engine samples the rain rate at the user's coordinates from the future rainfall maps. Onset, end, intensity and restart events are derived from this time series. Minute-by-minute output does not mean a new radar measurement every minute.

## Geographic conditions specific to Girne

The Beşparmak Mountains can partly or fully block low radar beams. The system computes this effect from the digital elevation model and the radar geometry and gives more weight to reliable observations. Using the two radars together can reduce some blind areas; however, it does not guarantee that every area can be observed.

# Software and system behaviour

cynowcast is designed as a modular system that can run on its own server. The radar processing and forecast engine are Python-based; the application layer delivers forecasts to the user through a map, an API and notifications.

| **Component**               | **Function and suggested technology**                                                                     |
|-----------------------------|-----------------------------------------------------------------------------------------------------------|
| **Data collection**         | Fetches radar volumes automatically and records timestamps and data integrity.                            |
| **Forecast engine**         | Python, NumPy, wradlib/xradar and PySTEPS; quality control, radar merging and forecasting.                |
| **Data storage**            | A file-based radar archive, plus PostgreSQL/PostGIS for spatial data, forecasts and subscription records. |
| **API and interface**       | TypeScript/Fastify; a web application with MapLibre for the map, rain chart and location queries.         |
| **Notification service**    | Web Push or Telegram; onset, end and meaningful forecast changes.                                         |
| **Local sensor connection** | Optional ESP32 and rain sensor; feeds local observations into the system.                                 |

## Forecast updates and uncertainty

When new radar volumes arrive, the forecasts are recomputed. If there is data delay, a radar outage or insufficient coverage, the system lowers its confidence level or does not give a forecast. Missing observations are never shown as if there were no rain. Notifications are updated as forecasts change; repeated alerts are limited.

## Scope and limits

The system is especially suited to large rain areas and moving showers. Drizzle, shallow clouds, sudden cell formation and local mountain-driven rain are harder to forecast. Actual radar coverage and forecast skill in Girne have not yet been measured; the project is a design concept and does not replace an official weather warning system.

## Technical sources

\[1\] Cyprus Open Data Portal — radar images: https://data.gov.cy/en/dataset/1067

\[2\] Agromet — raw radar data: https://agromet.dom.org.cy/stations_data/radar

\[3\] WMO WIS2 — Cyprus Department of Meteorology radar data description.

\[4\] PySTEPS — https://pysteps.readthedocs.io/

\[5\] wradlib — https://docs.wradlib.org/
