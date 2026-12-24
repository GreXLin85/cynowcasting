from datetime import datetime, timedelta, timezone

import pytest

from cynowcast.verify import user_reports as ur

T0 = datetime(2026, 12, 13, 15, 0, tzinfo=timezone.utc)


def snap(t0, p, raining):
    return {"t0": t0.isoformat(), "p": p, "raining_now": raining, "status": "ok", "events": []}


@pytest.fixture
def tmpfile(tmp_path, monkeypatch):
    monkeypatch.setattr(ur, "FILE", tmp_path / "reports.jsonl")
    monkeypatch.setattr(ur, "_snapshots", lambda lat, lon: [])
    return tmp_path


def test_record_validate_delete(tmpfile):
    r = ur.record(35.33, 33.32, "start", when_min=10, now=T0)
    assert r["t_event"] == (T0 - timedelta(minutes=10)).isoformat()
    with pytest.raises(ValueError):
        ur.record(35.33, 33.32, "storm")
    with pytest.raises(ValueError):
        ur.record(35.33, 33.32, "rain", intensity="huge")
    assert ur.recent()[0]["id"] == r["id"] and "lat" not in ur.recent()[0]
    assert ur.delete(r["id"]) and not ur.load() and not ur.delete("nope")


def test_evaluate_onset_and_states():
    # yağmur 15:30'da başladı; 15:00 ürünü başlangıcı 25. dk'da (15:25) öngörmüş → hata −5 dk
    p = [0.0] * 25 + [0.8] * 36
    rep_start = {"t_report": (T0 + timedelta(minutes=40)).isoformat(), "t_event": (T0 + timedelta(minutes=30)).isoformat(),
                 "kind": "start", "snapshots": [snap(T0, p, False), snap(T0 + timedelta(minutes=30), [0.9] * 61, True)]}
    # kuru bildirim, 20 dk önceki tahmin P=0.7 → yanlış alarm; radar şimdi kuru → doğru kuru
    rep_dry = {"t_report": (T0 + timedelta(minutes=20)).isoformat(), "t_event": None, "kind": "dry",
               "snapshots": [snap(T0, [0.7] * 61, False)]}
    e = ur.evaluate([rep_start, rep_dry])
    assert e["onset"]["n"] == 1 and e["onset"]["median_err_min"] == -5
    assert e["radar_now"]["hit"] == 1 and e["radar_now"]["correct_dry"] == 1
    assert e["forecast_10_60"]["hit"] == 2 and e["forecast_10_60"]["false"] == 1


def test_api_key_required(tmpfile, monkeypatch):
    from fastapi.testclient import TestClient
    from cynowcast.service import api
    kf = tmpfile / "report.env"
    kf.write_text('REPORT_KEY="abc123"\n')
    monkeypatch.setattr(api, "KEY_FILE", kf)
    c = TestClient(api.app)
    body = {"lat": 35.33, "lon": 33.32, "kind": "rain", "intensity": "light"}
    assert c.post("/v1/reports", json=body).status_code == 403
    assert c.post("/v1/reports", json=body, headers={"X-Report-Key": "wrong"}).status_code == 403
    r = c.post("/v1/reports", json=body, headers={"X-Report-Key": "abc123"})
    assert r.status_code == 200
    rid = r.json()["id"]
    assert c.get("/v1/reports", headers={"X-Report-Key": "abc123"}).json()["reports"][0]["id"] == rid
    assert c.delete(f"/v1/reports/{rid}", headers={"X-Report-Key": "abc123"}).status_code == 200
    assert c.post("/v1/reports", json={**body, "lat": 50}, headers={"X-Report-Key": "abc123"}).status_code == 422
