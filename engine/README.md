# engine: the forecast engine

A Python package (`cynowcast`) that reads the radar files, cleans them, merges them, moves the rain 60 min forward and serves the result as an HTTP API.
For the big picture, see the [architecture](../docs/architecture.md).

## Installation and tests

```bash
uv sync
```
```bash
uv run pytest -q
```

## Running

| What | Command |
|---|---|
| Radar collector | `uv run python -m cynowcast.ingest.collector` |
| Single forecast | `uv run python -m cynowcast.run --once` |
| Continuous forecasting | `uv run python -m cynowcast.run --loop` |
| API (port 8000) | `uv run uvicorn cynowcast.service.api:app --port 8000` |

Running as services, and credentials: [runbook](../docs/runbook.md).

## Package layout (`src/cynowcast/`)

| Folder | What it does |
|---|---|
| `ingest/` | Downloads and reads radar, AWS, satellite and Netatmo data |
| `qc/` | Clutter, interference and beam blockage |
| `composite/` | Merges the two radars on a 1 km grid |
| `nowcast/` | 60-min forecast with STEPS and RainNet |
| `point/` | Probability, start/end and a Turkish sentence for one location |
| `verify/` | Verification against ground observations, accuracy and history |
| `notify/` | Telegram bot |
| `service/` | FastAPI application |

Full list of modules: [architecture, module table](../docs/architecture.md).
