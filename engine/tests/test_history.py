import json
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest
from fastapi import HTTPException

from cynowcast.verify import history as h


def _row(t0: datetime, site: str, p: float, now_p: float = 0.0) -> dict:
    P = [now_p] + [p] * 12
    return {"t0": t0.isoformat(), "site": site, "lat": 35.0, "lon": 33.0, "P": P, "q50": [0.5 * x for x in P],
            "obs": [1.0] * 13, "blend": "rainnet", "obs_raw": None}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    fc = tmp_path / "fc"
    fc.mkdir()
    site = "aws:Άχνα"
    # 2026-12-22 yerel günü = 21 Aralık 22:00 UTC – 22 Aralık 22:00 UTC (UTC+2)
    t_prev = datetime(2026, 12, 21, 21, 50, tzinfo=timezone.utc)   # önceki yerel gün → dışarıda
    t_a = datetime(2026, 12, 21, 22, 10, tzinfo=timezone.utc)      # 00:10 yerel → içeride
    t_b = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)       # yağacak dedi
    t_c = datetime(2026, 12, 22, 21, 59, tzinfo=timezone.utc)      # 23:59 yerel → içeride
    rows21 = [_row(t_prev, site, 0.0), _row(t_a, site, 0.0), _row(t_a, "girne", 0.9)]
    rows22 = [_row(t_b, site, 0.8), _row(t_b, site, 0.8)]  # aynı t0 iki kez → tek
    rows22 += [_row(t_b + timedelta(minutes=10 * k), site, 0.1, now_p=1.0) for k in range(1, 6)]
    rows22 += [_row(t_c, site, 0.0)]
    (fc / "20261221.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows21))
    (fc / "20261222.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows22))
    monkeypatch.setattr(h, "VDIR", tmp_path)
    monkeypatch.setattr(h, "all_sites", lambda: {"girne": ("Girne merkez", 35.335, 33.319),
                                                 site: ("Άχνα", 35.04, 33.79)})
    ts = np.array([[t_b.timestamp() + 600 * k, 0.4 if k == 2 else 0.0] for k in range(1, 7)])
    monkeypatch.setattr(h, "_ground", lambda: ({}, {}, {"Άχνα": ts}))
    h._file_cache.clear()
    h._sites_cache.update(t=0.0, v=[])
    return site, t_a, t_b, t_c


def test_local_day_bounds_dedup_and_results(setup):
    site, t_a, t_b, t_c = setup
    q = h.query(site, "2026-12-22")
    t0s = [f["t0"] for f in q["forecasts"]]
    assert t0s[0] == t_a.isoformat() and t0s[-1] == t_c.isoformat()
    assert len(t0s) == len(set(t0s)) == 8
    fb = next(f for f in q["forecasts"] if f["t0"] == t_b.isoformat())
    assert fb["result"] == "hit" and fb["ground_wet"] is True and fb["radar_wet"] is True
    assert sum(q["counts"].values()) == 8
    fa = q["forecasts"][0]
    assert fa["result"] == "unknown" and fa["ground_wet"] is None  # o saatte ölçüm yok
    assert all("girne" != f.get("site") for f in q["forecasts"])
    assert q["ground"]["src"] == "aws" and any(o["mm"] > 0 for o in q["ground"]["obs"])


def test_unknown_site_and_bad_date(setup):
    with pytest.raises(KeyError):
        h.query("aws:yok", "2026-12-22")
    with pytest.raises(ValueError):
        h.query("girne", "22.12.2026")


def test_api_errors(setup):
    from cynowcast.service.api import history_day, history_sites
    assert history_sites()["default"] == "girne"
    with pytest.raises(HTTPException) as e:
        history_day(site="aws:yok", date="2026-12-22")
    assert e.value.status_code == 404
    with pytest.raises(HTTPException) as e:
        history_day(site="girne", date="2026/12/22")
    assert e.value.status_code == 422
