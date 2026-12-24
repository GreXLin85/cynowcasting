from datetime import datetime, timedelta, timezone

from cynowcast import calibration_regional as cr
from cynowcast.verify import accuracy as acc

NOW = datetime(2026, 12, 13, 17, 0, tzinfo=timezone.utc)


def test_regional_estimate_shrinks_to_global():
    t = NOW.timestamp()
    few = [{"site": f"na:{i}", "T": t, "g": 1.0, "r": 0.1, "lat": 35.3} for i in range(5)]
    d = cr.estimate(few, 14.0, now=t)
    assert d["regions"]["north"]["weight"] == 0 and d["regions"]["north"]["offset_db"] == 14.0
    many = [{"site": f"na:{i}", "T": t, "g": 1.0, "r": 0.1, "lat": 35.3} for i in range(30)]
    d = cr.estimate(many, 14.0, now=t)
    n = d["regions"]["north"]
    assert n["estimate_db"] == 16.0 and n["weight"] == 0.5 and n["offset_db"] == 15.0
    old = [dict(p, T=t - 40 * 86400) for p in many]
    assert cr.estimate(old, 14.0, now=t)["regions"]["north"]["n"] == 0


def test_regional_factor(tmp_path, monkeypatch):
    import json
    out = tmp_path / "c.json"
    out.write_text(json.dumps({"global_db": 14.0, "regions": {"north": {"offset_db": 12.4}, "south": {"offset_db": 15.0}}}))
    monkeypatch.setattr(cr, "OUT", out)
    cr._cache.update(mtime=None, d=None)
    assert cr.factor(34.9, 14.0) == 1.0               # güney: genel ofset
    assert abs(cr.factor(35.33, 14.0) - 10 ** (-1.6 / 16)) < 1e-9
    mid = cr.factor(35.10, 14.0)
    assert cr.factor(35.33, 14.0) < mid < 1.0


def test_alert_outcome_from_ground_evidence(tmp_path, monkeypatch):
    import json
    al = tmp_path / "alerts.jsonl"
    rows = [{"t": NOW.isoformat(), "kind": "start", "eta": (NOW + timedelta(minutes=20)).isoformat(), "lat": 35.336, "lon": 33.318},
            {"t": (NOW + timedelta(hours=3)).isoformat(), "kind": "start", "eta": (NOW + timedelta(hours=3, minutes=20)).isoformat(),
             "lat": 35.336, "lon": 33.318}]
    al.write_text("\n".join(json.dumps(r) for r in rows))
    monkeypatch.setattr(acc, "ALERTS", al)
    monkeypatch.setattr(acc, "DATA_DIR", tmp_path)
    import cynowcast.verify.ground as g
    import cynowcast.verify.user_reports as ur
    monkeypatch.setattr(g, "load_synop", lambda: [
        {"sid": "17510", "t": (NOW + timedelta(hours=1)).isoformat(), "wet": True},
        {"sid": "17510", "t": (NOW + timedelta(hours=4)).isoformat(), "wet": False}])
    start = NOW + timedelta(minutes=25)
    monkeypatch.setattr(ur, "load", lambda: [{"kind": "start", "lat": 35.34, "lon": 33.32, "t_report": (start + timedelta(minutes=10)).isoformat(),
                                              "t_event": start.isoformat()}])
    out = acc.alert_outcomes(now=NOW + timedelta(hours=8))
    assert [o["result"] for o in out] == ["tutmadı", "tuttu"]
    assert out[1]["timing_err_min"] == 5
    assert acc.alert_outcomes(now=NOW + timedelta(minutes=30))[0]["result"] == "bekleniyor"
