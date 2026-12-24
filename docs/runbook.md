# Runbook: install, run, stop

This page contains the commands you need to run the system. Each section is one task; details are in collapsible boxes.
Python commands run from inside `engine/` with `uv` (Python 3.12). The data directory is `data/`; you can change it with `CYNOWCAST_DATA`.

## Installation

```bash
cd engine && uv sync
```
```bash
cd web && pnpm install && pnpm build
```

- `pnpm install` copies the MapLibre worker file into `web/public/`.
- The DEM (Copernicus GLO-90, Cyprus tiles) must be under `data/dem/*.tif`. Blockage tables are written to `data/cache/` on first use.
- Install the service files:

```bash
cp deploy/systemd/cynowcast-* ~/.config/systemd/user/ && systemctl --user daemon-reload
```

The paths in the service files are for `/home/erol/projects/cynowcasting` and `/mnt/cydata`; edit them on another machine.

## Starting the services

Start them all and make them start automatically at boot:

```bash
systemctl --user enable --now cynowcast-{collector,run,api,web,eumetsat,netatmo,verify,telegram,tunnel}
```

Timers (clutter map and raw archive compression):

```bash
systemctl --user enable --now cynowcast-{clutter,archive}.timer
```

> Don't enable the clutter timer until at least 1–2 days of radar data have built up. A map built from empty data can damage the current map.

Status, restart, stop:

```bash
systemctl --user status 'cynowcast-*'
```
```bash
systemctl --user restart cynowcast-run cynowcast-api
```
```bash
systemctl --user stop 'cynowcast-*'
```

If the code changed, restart the relevant service; for the web, run `cd web && pnpm build` first.

## Services

The services are `systemd --user` units. Linger is on, so they run even without a login session; a crashed service restarts within 20 s.

| Service | What it does | Log (`data/logs/`) |
|---|---|---|
| `collector` | Collects radar (every 60 s) and AWS data | `collector.log` |
| `run` | Forecast loop: merge → STEPS + RainNet → product | `run.log` |
| `api` | FastAPI, port 8000 | `api.out` |
| `web` | Next.js, port 3000 | `web.out` |
| `eumetsat` | Satellite cloud mask and lightning, every 5 min | `eumetsat.out` |
| `netatmo` | 25 personal rain gauges, every 5 min | `netatmo.out` |
| `verify` | 14 SYNOP stations (including Girne (Kyrenia)), every 30 min; accuracy report | `verify.out` |
| `telegram` | @cynowcastbot: alerts, /durum (status), rain reports | `telegram.out` |
| `tunnel` | Cloudflare quick tunnel → port 3000 | `tunnel.out` |
| `clutter.timer` | Builds the clutter map every day at 03:30 UTC from the last 7 days | `clutter.out` |
| `archive.timer` | Compresses the raw archive losslessly every hour | `archive.log` |

All unit names start with `cynowcast-`.

## Putting the site on the internet

The tunnel gets a new `*.trycloudflare.com` address each time it starts. The current address:

```bash
grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' data/logs/tunnel.out | tail -1
```

- Access is public, with no login. Only port 3000 is exposed; the API is reached through Next via `/api/*`.
- A permanent address needs a named tunnel with a Cloudflare account and a domain (`cloudflared tunnel login`).
- Data permission from the Department of Meteorology for continuous public use is still an open issue.

## Common tasks

| Task | Command (from inside `engine/`) |
|---|---|
| Produce a single product | `uv run python -m cynowcast.run --once` |
| Run the tests | `uv run pytest -q` |
| Backfill the last 61 hours from S3 | `uv run python -m cynowcast.ingest.backfill --workers 3` |
| Update / view the calibration | `uv run python -m cynowcast.calibration` |
| Refresh the regional calibration | `uv run python -m cynowcast.calibration_regional` |
| Build the clutter map now | `systemctl --user start cynowcast-clutter.service` |
| Accuracy report for the last 7 days | `uv run python -m cynowcast.verify.report 7` |
| Refresh the research index | `python3 research/build_index.py` (from the project root) |

<details>
<summary>Other one-off jobs</summary>

| Job | Command |
|---|---|
| Backfill MTG data | `uv run python -m cynowcast.ingest.eumetsat backfill 2026-12-09T23:50 2026-12-12T18:40` |
| Rebuild the static clutter map | `uv run python -c "from cynowcast.qc.clutter import build_static_map; build_static_map()"` |
| Build clutter v2 by hand | `uv run python -m cynowcast.qc.clutter build` |
| Compress the raw archive | `uv run python -m cynowcast.ingest.archive --jobs 2` |
| Backfill past SYNOP | `uv run python -m cynowcast.verify.ground fetch 2026-12-09T18:00 2026-12-12T20:00` |
| Main experiment set | `uv run python ../experiments/exp_main.py [motion methods cross comp]` → `experiments/results/exp_main.json` |
| Point event experiment | `uv run python ../experiments/exp008_point_events.py 30` |
| Ground verification backtest | `uv run python ../experiments/exp014_ground_verify.py` (EXP-014) |
| Add seed pairs to the regional calibration | `uv run python -m cynowcast.calibration_regional seed` (from the EXP-015 archive) |
| Summary of user reports | `uv run python -m cynowcast.verify.user_reports` |
</details>

## Troubleshooting

| Symptom | Check |
|---|---|
| The interface says "veri yok" ("no data") | `curl -s localhost:8000/v1/status` and `tail data/logs/collector.log`. If the last scan is older than 40 min, the forecast is hidden on purpose. |
| The product isn't updating | `tail data/logs/run.log` and `ls -l data/products/latest` |
| Empty map, worker error | Does `web/public/maplibre-gl-worker.mjs` exist? `pnpm install` copies it again. |
| The disk is filling up | `du -sh data/*` and `df -h /mnt/cydata`. See the [Storage](#storage) section below. |
| The machine freezes, services die | Run heavy experiments with a memory limit (below). |

Heavy local jobs can kill the live services (`run` uses ~2 GB). Run them with a memory limit:

```bash
systemd-run --user --scope -p MemoryMax=1500M -p MemorySwapMax=128M uv run python ...
```

## Credentials

All secrets live outside the project, under `~/.config/cynowcast/`, with permission 600.

| File | Contents | Renewal |
|---|---|---|
| `eumetsat.env` | `EUMETSAT_CONSUMER_KEY/SECRET` | https://api.eumetsat.int/api-key/ |
| `netatmo.env` | client id/secret, access/refresh token | The token renews itself |
| `telegram.env` | `TELEGRAM_TOKEN`, `TELEGRAM_USERNAME` | BotFather |
| `report.env` | `REPORT_KEY` (user report key) | Change the value in the file |

<details>
<summary>If the Netatmo token becomes invalid</summary>

For example, the refresh token becomes invalid when the account password changes.
At https://dev.netatmo.com/apps → cynowcast → Token generator, create a new token with the `read_station` scope and write it to the file. The account password is never stored anywhere.
</details>

## Telegram bot

- The bot accepts only the `TELEGRAM_USERNAME` user. On the first message, the chat ID is written to `data/notify/telegram.json`.
- The alert location is Girne by default; it is updated if a location is shared from Telegram.
- **If the token leaks:** BotFather → /revoke → write the new token to the env file → `systemctl --user restart cynowcast-telegram`.
- Before changing the rules, replay them on logged forecasts: `uv run python ../experiments/exp018_bot_replay.py` ([EXP-018](experiments/EXP-018-bot-alert-logic.md)).

<details>
<summary>Alert rules (<code>notify/telegram.py: decide</code>)</summary>

- If the start is ≤ 30 min away, a single alert.
- If the expected time shifts by ≥ 15 min, one update.
- If the expectation goes away, a notice: highest probability < 35%, or 30 min after the expected time.
- While it is raining, "diniyor" ("stopping") if the stop is ≤ 30 min away. If the end shifts, "uzun sürüyor" ("lasting longer"); if it pauses and comes back, "bitmedi" ("not over").
- If intensity rises above what was said (≥ moderate), "kuvvetleniyor" ("getting heavier").
- After the rain ends, a 20-min dry wait before a new alert.
- If data is cut off for 45 min, one alert.
- **Automatic questions:** after a "başlıyor" ("starting") alert, "Yağmur başladı mı?" ("Has the rain started?") 10 min after the expected time; after "diniyor"/"dindi" ("stopping"/"stopped"), "Dindi mi?" ("Has it stopped?"). If a matching report was made in between, the question is dropped; a question more than 60 min late is not asked. Pending questions are in `telegram.json` → `asks`.
- **Thunder:** if there was lightning within 40 km in the last 30 min, a "⚡" line is added to the alert. If there was lightning within 20 km in the last 20 min, a separate "⚡ Yakınında şimşek" ("⚡ Lightning near you") message is sent (at most once an hour). The source is MTG LI (`lightning.py`), with a ~6–16 min delay.
- Every alert sent is written to `data/notify/alerts.jsonl`; the accuracy page reads from there.
- Reports from Telegram go to the same file as those from the web (`data/verify/reports.jsonl`, with "telegram" in the note field).
</details>

## Accuracy and history pages

- **`/isabet`** (Ayrıntılar → "Tahminler ne kadar tuttu?", i.e. Details → "How accurate were the forecasts?"), API `GET /v1/accuracy`. An alert's outcome is decided by independent ground evidence: user reports, SYNOP, Netatmo; within 10 km, by the expected time + 30 min.
- **`/gecmis`** (Ayrıntılar → "Geçmiş tahminleri incele", i.e. Details → "Review past forecasts"). You pick a point and a day; the address can be shared in the form `?nokta=girne&gun=2026-12-13`. API `GET /v1/history/sites`, `GET /v1/history?site=girne&date=2026-12-13`. Full forecast maps are not kept.
- The `verify` service refreshes `data/verify/report.json` and `data/cache/calibration_regional.json` every 30 min.

<details>
<summary>Forecast log and observation files</summary>

- For every product, `run.py` writes the 0–60 min probability series for the verification points to `data/verify/fc/YYYYMMDD.jsonl`. Points: Girne centre, 14 SYNOP stations, Netatmo gauges, DoM AWS; ~93 points in total. Extra time ~5 s.
- Observations: `data/verify/synop.jsonl`, `data/netatmo/*.jsonl`, `data/aws/obs.jsonl`.
</details>

## User rain reports

- To authorize a device, open the site once with `…/?key=<REPORT_KEY>`. The key is saved in the browser and removed from the address.
- The report button appears only on a device with the key. Limit: 30 reports per hour.
- To change the key, edit `report.env`. No restart is needed; old devices get 403.
- Records are in `data/verify/reports.jsonl`.

## Storage

Principle: everything that might be useful is kept on the extra disk, and the disk is grown if needed. Growing directories live on `/mnt/cydata` (50 GB) and appear under `data/` as symlinks.

| Data | What is kept | Size |
|---|---|---|
| Reduced radar (`reduced`) | 8 elevations, the needed moments; never deleted | 4–9 MB / scan |
| Raw radar (`keep`) | Rainy scans only; lossless Zstandard; never deleted | 33–48 MB / scan |
| Satellite, Netatmo, SYNOP, AWS, forecast log | Everything, forever | small |

Disk fill rate: ~1.3 GB on a dry day, 3–14 GB on a rainy day. When free space drops below 10 GB, a warning goes to the log; below 5 GB, the oldest raw files start being deleted.

<details>
<summary>Storage details</summary>

**Disk layout**
- Root disk: code, `.venv`, `data/products`, `data/logs`, `data/cache`.
- `/mnt/cydata` (ext4, `nofail` in `/etc/fstab`): `reduced`, `keep`, `composites`, `aws`, `modal`, `models`, `eumetsat`, `netatmo`, `verify`.
- If the disk is not mounted, `RequiresMountsFor` keeps the collector and the loop from starting, so the root disk doesn't fill up.

**Reduced radar**
- The engine reads only scan0–4; the higher scans are kept for VPR and 3D analysis.
- On rainy scans the file grows to ~9 MB.

**Raw radar**
- Rule for counting a scan as rainy: share of >20 dBZ in scan0 > 0.006.
- Repacked losslessly from gzip-6 to Zstandard-19 (`cynowcast.ingest.archive`). Names, structure and attributes stay the same; each file is compared byte by byte before it replaces the original.
- Reading needs `import hdf5plugin`; the `cynowcast` package does this itself (it was also added to the Modal image).
- The timer runs every hour and processes uncompressed files older than 10 minutes (`--jobs 1`, lock `data/keep/.archive.lock`).
- The gain is only ~6–8%, because most moments are noise. On one file, relative to gzip-6: zstd-19 93%, zstd-22 93%, lzma-9e 91%, bzip2 99%, gzip-9+shuffle 100%; JPEG-XL/PNG/JPEG-LS/JPEG2000 and ray differencing are worse (108–172%).
- Decision: lossless only. Zeroing the noise in empty gates would have saved ~60%; this was rejected.

**Emergency protection** (`collector.ensure_free_space`)
- < 10 GB free: a warning on every loop.
- < 5 GB free: first the oldest raw files, then the oldest dry reduced scans are deleted. Rainy reduced scans are never deleted.
</details>

## Resource limits

This machine: 6 cores, 11 GB RAM, no GPU.

- The live loop (STEPS 2 km / 20 members + RainNet 2 km) ≈ 2.2 GB memory, ~20 s per product.
- 1 km / 20 members ≈ 3 GB and takes 60–165 s; don't use it on this machine.
- Run experiments one at a time; LINDA is multi-core and memory-hungry.
- The `/tmp` quota is small; write large intermediate files under `data/`.

## Modal (heavy experiments and GPU)

1 km STEPS, LINDA and ML training are too heavy for this machine; these jobs run on [Modal](https://modal.com/) (`experiments/modal_app.py`). Run the commands from inside `engine/`.

<details>
<summary>Modal commands and cost</summary>

| Job | Command |
|---|---|
| Upload the composite archive | `uv run python -c "…frames_lowest.npz…"` (see EXP-005) → `modal volume put -f cynowcast ../data/modal/frames_lowest.npz /frames_lowest.npz` |
| Heavy CPU backtest (1 km STEPS, LINDA, VET-STEPS) | `uv run --with modal==1.7.0 modal run ../experiments/modal_app.py::heavy` → `experiments/results/modal_heavy.json` |
| GPU ML (TinyUNet, RainNet, leave-one-day-out CV) | `uv run --with modal==1.7.0 modal run ../experiments/modal_app.py::ml` → `modal_ml.json` |
| Point event experiment + EXP-007 sampling | `uv run --with modal==1.7.0 modal run ../experiments/modal_app.py::point` |
| EXP-010 RainNet blend | `uv run python ../experiments/build_frames.py` → `modal volume put -f cynowcast ../data/modal/frames_priority.npz /frames_priority.npz` → `uv run --with modal==1.7.0 modal run ../experiments/modal_app.py::blend --stride 1 --chunk 24` → `uv run python ../experiments/exp010_blend_fit.py` |
| Ground verification forecasts | `modal_app.py::ground` |

Total for the first round of experiments **~$2.45**: heavy CPU backtest $1.04, RainNet blend $0.89, GPU ML $0.32, smoke tests and the point experiment $0.10, EXP-014 forecasts ~$0.1.
</details>

## Calibration after a composite change

The calibration offset changes along with the composite. If `ENGINE["composite"]` or `ENGINE["rfi"]` changes, rebuild the calibration pairs.

<details>
<summary>Steps</summary>

1. Run `experiments/exp021_frames.py`, then `experiments/exp021_rebuild_cal.py`. They produce `data/cache/new_*` without touching the live files (~20 + 10 min).
2. Stop the `cynowcast-run` and `cynowcast-verify` services, swap the files, and start the services.

The scripts are written for the `union3500` + `rfi` setting; update them for any other setting.
</details>
