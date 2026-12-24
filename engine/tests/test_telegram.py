from datetime import datetime, timedelta, timezone

from cynowcast.notify.telegram import decide as _decide, due_asks


def decide(*a):
    return _decide(*a)[:3]

NOW = datetime(2026, 12, 13, 16, 0, tzinfo=timezone.utc)


def fc(raining=False, start=None, stop=None, status="ok", max_p=0.7):
    ev = []
    if start is not None:
        ev.append({"kind": "start", "earliest": start - 5, "likely": start, "latest": start + 5})
    if stop is not None:
        ev.append({"kind": "stop", "earliest": stop - 5, "likely": stop, "latest": stop + 5})
    return {"status": status, "raining_now": raining, "events": ev, "max_p": max_p, "peak_class": "hafif",
            "subline": "", "t0": NOW.isoformat()}


def test_start_alert_once_then_raining_then_stop():
    ep, msg, btn = decide({"state": "dry"}, fc(start=15), NOW)
    assert ep["state"] == "alerted" and "~15 dk içinde başlıyor" in msg and "18:15" in msg and btn
    ep, msg, _ = decide(ep, fc(start=8), NOW + timedelta(minutes=9))
    assert msg is None  # küçük kayma: tekrar yok
    ep, msg, _ = decide(ep, fc(raining=True), NOW + timedelta(minutes=18))
    assert ep["state"] == "raining" and msg is None  # önceden uyarıldı, "başladı" tekrarlanmaz
    ep, msg, _ = decide(ep, fc(raining=True, stop=10), NOW + timedelta(minutes=27))
    assert "diniyor" in msg
    ep, msg, _ = decide(ep, fc(raining=True, stop=5), NOW + timedelta(minutes=36))
    assert msg is None
    ep, _, _ = decide(ep, fc(), NOW + timedelta(minutes=45))
    ep, msg, _ = decide(ep, fc(), NOW + timedelta(minutes=54))
    assert ep["state"] == "dry" and msg is None  # diniyor zaten söylendi
    ep, msg, _ = decide(ep, fc(start=10), NOW + timedelta(minutes=63))
    assert msg is None  # bekleme süresi (20 dk) dolmadı
    ep, msg, _ = decide(ep, fc(start=10), NOW + timedelta(minutes=80))
    assert msg and "başlıyor" in msg


def test_far_start_no_alert_and_cancel():
    ep, msg, _ = decide({"state": "dry"}, fc(start=45), NOW)
    assert msg is None and ep["state"] == "dry"
    ep, msg, _ = decide({"state": "dry"}, fc(start=10), NOW)
    ep, msg, _ = decide(ep, fc(max_p=0.1), NOW + timedelta(minutes=9))
    assert msg is None
    ep, msg, _ = decide(ep, fc(max_p=0.1), NOW + timedelta(minutes=18))
    assert ep["state"] == "dry" and "ortadan kalktı" in msg


def test_unannounced_rain_and_eta_update():
    ep, msg, btn = decide({"state": "dry"}, fc(raining=True), NOW)
    assert "başladı" in msg and ep["state"] == "raining" and btn
    ep, _, _ = decide({"state": "dry"}, fc(start=10), NOW)
    ep, msg, _ = decide(ep, fc(start=25), NOW + timedelta(minutes=9))
    assert msg and msg.startswith("🔄")


def test_nodata_once_and_recovery():
    ep, msg, _ = decide({"state": "dry"}, fc(status="no_data"), NOW)
    assert msg is None
    ep, msg, _ = decide(ep, fc(status="no_data"), NOW + timedelta(minutes=50))
    assert "Radar verisi gelmiyor" in msg
    ep, msg, _ = decide(ep, fc(status="no_data"), NOW + timedelta(minutes=60))
    assert msg is None
    ep, msg, _ = decide(ep, fc(), NOW + timedelta(minutes=70))
    assert "yeniden geliyor" in msg


def test_start_alert_with_duration_and_end():
    ep, msg, _ = decide({"state": "dry"}, fc(start=25, stop=50), NOW)
    assert "~25 dk içinde başlıyor" in msg and "~25 dk sürmesi, saat 18:50 civarı bitmesi" in msg
    ep, msg, _ = decide({"state": "dry"}, fc(start=25), NOW)
    assert "dinmesi beklenmiyor" in msg


def test_kinds_and_thunder_line():
    lt = {"flashes": 3.0, "nearest_km": 25, "window_min": 30}
    ep, msg, _, kind = _decide({"state": "dry"}, fc(start=15), NOW, lt)
    assert kind == "start" and "⚡" in msg and "25 km" in msg
    _, msg, _, _ = _decide({"state": "dry"}, fc(start=15), NOW, {"flashes": 1, "nearest_km": 55})
    assert "⚡" not in msg
    _, _, _, kind = _decide(ep, fc(start=35), NOW + timedelta(minutes=9))
    assert kind == "update"


def test_due_asks():
    a = [{"type": "start", "at": (NOW + timedelta(minutes=10)).isoformat(), "since": NOW.isoformat()}]
    ask, keep = due_asks(a, NOW + timedelta(minutes=5), [])
    assert not ask and keep == a
    ask, keep = due_asks(a, NOW + timedelta(minutes=11), [])
    assert ask == a and not keep
    rep = [{"kind": "rain", "t_report": (NOW + timedelta(minutes=3)).isoformat()}]
    ask, keep = due_asks(a, NOW + timedelta(minutes=11), rep)
    assert not ask and not keep  # zaten bildirildi → sorma
    ask, keep = due_asks(a, NOW + timedelta(minutes=90), [])
    assert not ask and not keep  # bayatladı


def m(x):
    return NOW + timedelta(minutes=x)


def test_stop_revised_when_rain_continues():
    """EXP-018: 15 Aralık — 'diniyor' dendikten sonra sağanak geldi, haber gitmedi."""
    ep, _, _, kind = _decide({"state": "raining"}, fc(raining=True, stop=10), m(0))
    assert kind == "stopping"
    _, _, _, kind = _decide(ep, fc(raining=True, stop=40), m(9))
    assert kind is None  # son mesajdan 15 dk geçmedi
    ep2, msg, _, kind = _decide(ep, fc(raining=True, stop=20), m(18))
    assert kind == "continuing" and "uzun sürüyor" in msg
    ep3, msg, _, kind = _decide(ep2, fc(raining=True), m(36))
    assert kind == "continuing" and "1 saat içinde" in msg
    _, _, _, kind = _decide(ep3, fc(raining=True, stop=10), m(54))
    assert kind == "stopping"  # yeni bitiş yeniden söylenir


def test_resume_after_short_break():
    ep, _, _, _ = _decide({"state": "raining"}, fc(raining=True, stop=5), m(0))
    ep, _, _, _ = _decide(ep, fc(), m(9))
    ep, msg, _, kind = _decide(ep, fc(start=12), m(18))
    assert kind == "resume" and "bitmedi" in msg
    ep, _, _, _ = _decide(ep, fc(), m(27))
    _, _, _, kind = _decide(ep, fc(), m(36))
    assert kind == "stopped"


def test_heavier_once():
    heavy = {**fc(raining=True, stop=20), "radar_class": "kuvvetli"}
    ep, msg, _, kind = _decide({"state": "raining", "told": 1}, heavy, m(0))
    assert kind == "heavier" and "radar kuvvetli" in msg
    _, _, _, kind = _decide(ep, heavy, m(9))
    assert kind is None


def test_no_cancel_while_uncertain_or_radar_wet():
    ep, _, _, _ = _decide({"state": "dry"}, fc(start=10), m(0))
    for k in (9, 18, 27):
        ep, _, _, kind = _decide(ep, fc(max_p=0.45), m(k))
        assert kind is None and ep["state"] == "alerted"
    wet, _, _, kind = _decide(ep, {**fc(max_p=0.2), "p_radar": 0.7}, m(30))
    assert wet["state"] == "raining" and kind is None
    ep, _, _, _ = _decide(ep, fc(max_p=0.45), m(41))
    _, _, _, kind = _decide(ep, fc(max_p=0.45), m(50))
    assert kind == "cancel"  # ETA + 30 dk: artık kapanır
