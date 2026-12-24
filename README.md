# cynowcast

**Will it rain where you are in Cyprus in the next 60 minutes?** cynowcast answers that question in one sentence by looking at the two radars of the Cyprus Department of Meteorology.
The forecast covers the whole island, minute by minute, for your exact location: "Yağmur 10–20 dk içinde başlıyor, yaklaşık 35 dk sürer." ("Rain starts in 10–20 min and lasts about 35 min.") The default location is Girne (Kyrenia); you can share your location or pick a place on the map.

<p>
  <img src="docs/screenshots/10-mobile-rain.png" alt="Screen saying rain starts in 10–20 min" width="240">
  &nbsp;
  <img src="docs/screenshots/14-mobile-live-map.png" alt="Radar map" width="240">
</p>

## How does it work?

```mermaid
flowchart LR
  A[Larnaca and Paphos radars<br/>a scan every ~9 min] --> B[Cleaning<br/>clutter, interference]
  B --> C[Merge the two radars<br/>into one map]
  C --> D[Move the rain forward<br/>STEPS + RainNet]
  D --> E[Probability and sentence<br/>for your location]
  E --> F[Web page<br/>and Telegram alert]
```

1. **Collect.** Radar files stay online for only 2.5 hours, so they are downloaded every minute.
2. **Clean.** Echoes from mountains and the sea are removed, along with interference from an outside transmitter at the Paphos radar.
3. **Forecast.** The rain is moved 60 min forward along its direction of motion. This produces 20 different possible futures.
4. **Point.** The share of possible futures that show rain around your location gives the probability.
5. **Honesty.** If the radar can't see, the app says "no data", never "no rain".

Details: [architecture](docs/architecture.md).

## How accurate is it?

Live forecasts over a 12-day winter period, checked against ground observations ("will it rain in the next hour?"):

| Measure | Value | Meaning |
|---|---|---|
| Detection (POD) | 25% | For a quarter of the rainy hours, "rain is coming" was said in advance. |
| Precision (1 − FAR) | 66% | When "rain is coming" was said, it really rained two times out of three. |
| Telegram alerts | 3 of 4 | Of the alerts with a known outcome, 3 were right. |

The false alarm rate goes up on dry days. The island's north coast (including Girne) is the hardest area: it is far from both radars and sits behind the Beşparmak (Kyrenia) range. Definitions of the measures: [glossary](docs/glossary.md).

## Quick start

You need: Linux, [uv](https://docs.astral.sh/uv/) for Python 3.12, Node.js and pnpm.

```bash
cd engine && uv sync
```
```bash
cd web && pnpm install && pnpm build
```

To produce a single forecast (after downloading the latest radar files):

```bash
cd engine && uv run python -m cynowcast.run --once
```

Continuous running, services and credentials: [runbook](docs/runbook.md). The service files are under [`deploy/systemd/`](deploy/systemd/).

## What's in the repo?

| Folder | Contents |
|---|---|
| [`engine/`](engine/) | Python forecast engine, API and tests |
| [`web/`](web/) | Next.js interface: home page, `/isabet` (accuracy), `/gecmis` (history) |
| [`experiments/`](experiments/) | Experiment scripts and small result files |
| [`docs/`](docs/README.md) | Architecture, decisions, experiments, runbook |
| [`research/`](research/README.md) | 125 source cards and a [research synthesis](research/synthesis.md) |
| [`deploy/`](deploy/) | systemd service files |

## Documentation

| Question | Document |
|---|---|
| How does the system work? | [Architecture](docs/architecture.md) |
| How do I start and stop it? | [Runbook](docs/runbook.md) |
| Where does the data come from? | [Data sources](docs/data-sources.md) |
| Why was it decided this way? | [Decisions and experiments](docs/README.md) |
| What does this term mean? | [Glossary](docs/glossary.md) |
| How are the docs written? | [Writing guide](docs/writing-guide.md) |

## Acknowledgements

Radar and station data: Cyprus Department of Meteorology. Forecast methods: [pysteps](https://pysteps.github.io/) and [RainNet](https://github.com/hydrogo/rainnet).
No permission was obtained from the Department of Meteorology for public, continuous use of the data; this is an experimental, personal project.
