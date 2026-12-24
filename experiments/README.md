# experiments: experiment scripts

Each `expNNN_*.py` script is the code for one experiment. The question, result and decision are in the document with the same number under [docs/experiments/](../docs/README.md#experiments).

- Run the scripts from inside `engine/`: `uv run python ../experiments/<script>.py`.
- Heavy jobs run on [Modal](https://modal.com/): `modal_app.py` (see [runbook, Modal](../docs/runbook.md#modal-heavy-experiments-and-gpu)).
- Small result files are under `results/`. Results larger than 10 MB are not in the repo.

| Script | Purpose |
|---|---|
| `exp_main.py` | Motion, method and cross experiments (EXP-005/006/009) |
| `make_demo_products.py`, `demo_api.sh` | Show interface states (rain, stale data, no data) with synthetic products |
| `build_frames.py` | Prepare the composite archive for Modal |
| `wis2_listen.py` | Listen to WIS2 notifications |
| `inspect_odim.py`, `plot_now.py` | Inspect files and composites |
