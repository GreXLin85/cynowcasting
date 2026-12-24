"""Agromet otomatik istasyon (AWS) 10 dk gözlemleri — radar kalibrasyonu için yer gerçeği.

/stations_data/get_stations       → istasyon listesi (ad, enlem, boylam, yükseklik)
/stations_data/get_stations_data  → son 10 dk: sıcaklık, rüzgâr, nem, yağış (mm/10 dk)
'date_time' alanı YEREL saat (Europe/Nicosia), ör. "15:10 - 15:20, 12/12/2026".
"""
from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo

import requests

from cynowcast.config import DATA_DIR

BASE = "https://agromet.dom.org.cy"
UA = {"User-Agent": "cynowcast-research/0.1"}
OUT = DATA_DIR / "aws"
TZ = ZoneInfo("Europe/Nicosia")


def parse_window_end(s: str) -> datetime:
    """'15:10 - 15:20, 12/12/2026' → pencere sonu, UTC."""
    times, date = s.split(",")
    end = times.split("-")[1].strip()
    dt = datetime.strptime(f"{date.strip()} {end}", "%d/%m/%Y %H:%M").replace(tzinfo=TZ)
    return dt.astimezone(ZoneInfo("UTC"))


def fetch_stations() -> list[dict]:
    r = requests.get(f"{BASE}/stations_data/get_stations", headers=UA, timeout=30)
    r.raise_for_status()
    st = r.json()["stations_data"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stations.json").write_text(json.dumps(st, ensure_ascii=False, indent=1))
    return st


def poll() -> bool:
    """Yeni 10 dk pencere varsa data/aws/obs.jsonl'e ekle. Dönüş: yeni mi?"""
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "stations.json").exists():
        fetch_stations()
    r = requests.get(f"{BASE}/stations_data/get_stations_data", headers=UA, timeout=30)
    r.raise_for_status()
    d = r.json()
    stamp = OUT / "last_window.txt"
    if stamp.exists() and stamp.read_text() == d["date_time"]:
        return False
    end = parse_window_end(d["date_time"])
    rows = d.get("sorted_by_rain") or d.get("sorted_by_temp") or []
    rec = {"window": d["date_time"], "end_utc": end.isoformat(), "obs": rows}
    with open(OUT / "obs.jsonl", "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    stamp.write_text(d["date_time"])
    return True
