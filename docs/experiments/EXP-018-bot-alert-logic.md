# EXP-018: Does the Telegram bot correctly report that rain is starting and continuing?

> **Answer:** The old rules gave no warning of the 15 December downpour. In replay, the fixed rules warned of 7 of 9 events, and false cancellations went 1 → 0.
> Decision: no ADR · Code: `notify/telegram.py: decide`, script `experiments/exp018_bot_replay.py`

## What we tried

At 01:14 on 15 December the bot said "diniyor" ("easing off"). At 02:34 a 36.6 mm/h downpour hit Girne (Kyrenia), and no new message was sent.
At 16:02 the same day, while it was raining, it said "beklenti kalktı" ("no longer expected").
We found three causes and fixed the decision rules. We replayed the old and new rules over 9 rain events from 13 Dec 14:00 → 16 Dec 10:00.

## Result

| | Old | New |
|---|---|---|
| Events warned of | 6/9 | 7/9 |
| False alarms | 2 | 2 |
| False cancellations | 1 | 0 |
| 15 Dec downpour | no warning | "kuvvetleniyor" ("getting heavier") at 02:10, "bitmedi" ("not over yet") at 02:29 |
| Total messages | 17 | 24 |

## Limitations

- The rules were tuned and tested on the same 4 days; this is not an independent test.
- A single gauge, 15 min resolution, read by hand from a web page. Probabilities were interpolated from the 5 min log; the intensity factor was fixed at 0.76.
- The two missed events (14 Dec 03:04, 15 Dec 04:34) were not due to bot rules: the forecast probability never reached 0.5.

<details>
<summary>Method and full results</summary>

**Script:** `experiments/exp018_bot_replay.py` · **Code:** `notify/telegram.py: decide`

### Causes

1. "Diniyor" was said only once per rain spell and was not corrected even if the forecast changed.
2. When the onset event (P ≥ 0.5) disappeared, it was cancelled even at P = 0.49.
3. "Yağıyor" ("raining") came only from the forecast shifted ~7 min ahead; the latest radar scan was not used.

### Fix

- If the end time slips by ≥ 15 min, the bot says "beklenenden uzun / hâlâ sürüyor" ("longer than expected / still going"). The same applies if it is still raining 15 min past the stated time.
- If rain pauses and starts again, the bot says "bitmedi".
- If intensity rises above what was stated (at least "orta", "moderate"), the bot says "kuvvetleniyor" (from the forecast or the radar).
- Cancelling needs a maximum probability < 0.35, or ETA + 30 min.
- `p_radar` and `radar_class` were added to the API.
- Follow-up messages are at least 15 min apart; "kuvvetleniyor" does not wait.

### Replay period

13 Dec 14:00 → 16 Dec 10:00, 9 rain events. The result table is above.

</details>
