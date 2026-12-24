from cynowcast.verify.ground import parse_synop


def test_synop_manned_rain_codes():
    # ww=80 (sağanak) → ıslak; ww=21 (son 1 saatte yağmur) → ıslak
    r = parse_synop("17510,2026,12,11,07,00,AAXX 11074 17510 41559 70000 10140 20094 30200 40210 55009 78022==")
    assert r["ww"] == 80 and r["wet"] is True
    r = parse_synop("17510,2026,12,10,00,00,AAXX 10004 17510 11560 70000 10113 20060 30190 40199 56007 69921 72122 83850 333 81625==")
    assert r["ww"] == 21 and r["wet"] is True


def test_synop_no_weather_group_is_dry_and_section3_ignored():
    # ix=2: önemli hadise yok → kuru; 333 sonrası gruplar (ör. 7xxxx benzeri) okunmamalı
    r = parse_synop("17510,2026,12,10,06,00,AAXX 10064 17510 12560 50000 10120 20057 30206 40215 52014 69922 82130 333 20095 31008 70002==")
    assert r["ix"] == "2" and r["ww"] is None and r["wet"] is False


def test_synop_thunder_without_precip_and_bad_lines():
    r = parse_synop("17510,2026,12,10,06,00,AAXX 10064 17510 11560 50000 10120 20057 30206 40215 52014 71700==")
    assert r["ww"] == 17 and r["wet"] is False
    r = parse_synop("17510,2026,12,10,06,00,AAXX 10064 17510 11560 50000 10120 20057 30206 40215 52014 72900==")
    assert r["wet"] is None  # ww=29 belirsiz
    assert parse_synop("garbage") is None
