"""Geçmiş tahmin sorgusu (arayüz /gecmis): tahmin günlüğü (verify/fc) + o anki radar durumu + yer gözlemi.

Bir gün = Kıbrıs yerel günü (Asia/Nicosia). Her tahmin satırı: t0, P/q50 (öncü 0..60 dk, 5 dk adım).
"Radar" serisi aynı noktanın sonraki ürünlerindeki öncü-0 değeridir (o anki radar gözlemi).
Yer gözlemi: istasyonun kendisi (SYNOP/AWS/Netatmo); "girne" noktası için Girne SYNOP (17510).
Kullanıcı bildirimleri ve konumları burada YOK (genel sayfa).
"""
from __future__ import annotations

import json
import re
import threading
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from cynowcast.verify.ground import SYNOP_STATIONS, VDIR, all_sites

TZ = ZoneInfo("Asia/Nicosia")
RAIN_P = 0.5  # "yağacak" eşiği (isabet sayfasıyla aynı)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AWS_NAMES = {"LCLK": "Larnaka Havalimanı", "LCPH": "Baf Havalimanı"}

_lock = threading.Lock()
_file_cache: dict = {}
_ground_cache: dict = {"t": 0.0}


def _aws_label(name: str, file_name: str | None) -> str:
    if file_name in AWS_NAMES:
        return AWS_NAMES[file_name]
    if file_name:
        return file_name.replace("_", " ").title()
    return name


_sites_cache: dict = {"t": 0.0, "v": []}


def sites() -> list[dict]:
    with _lock:
        if time.time() - _sites_cache["t"] < 600 and _sites_cache["v"]:
            return _sites_cache["v"]
    v = _sites()
    with _lock:
        _sites_cache.update(t=time.time(), v=v)
    return v


def _sites() -> list[dict]:
    from cynowcast.config import DATA_DIR
    aws_file = {}
    p = DATA_DIR / "aws" / "stations.json"
    if p.exists():
        aws_file = {s["station_name"]: s.get("station_file_name") for s in json.loads(p.read_text())}
    out = []
    for sid, (name, lat, lon) in all_sites().items():
        src = sid.split(":", 1)[0] if ":" in sid else "girne"
        if src == "girne":
            label = "Girne merkez"
        elif src == "synop":
            label = f"{SYNOP_STATIONS[sid.split(':', 1)[1]][0]} (meteoroloji istasyonu)"
        elif src == "aws":
            label = _aws_label(name, aws_file.get(name))
        else:
            label = f"Netatmo {lat:.3f}, {lon:.3f}"
        out.append({"id": sid, "name": label, "src": src, "lat": round(lat, 4), "lon": round(lon, 4)})
    order = {"girne": 0, "synop": 1, "aws": 2, "na": 3}
    out.sort(key=lambda s: (order[s["src"]], s["name"]))
    return out


def days() -> list[str]:
    """Kaydı olan yerel günler (UTC dosyalarından türetilir; ilk/son gün kısmi olabilir)."""
    utc = sorted(p.stem for p in (VDIR / "fc").glob("*.jsonl"))
    if not utc:
        return []
    first = datetime.strptime(utc[0], "%Y%m%d").replace(tzinfo=timezone.utc).astimezone(TZ).date()
    last = datetime.now(TZ).date()
    n = (last - first).days
    return [(first + timedelta(days=i)).isoformat() for i in range(n + 1)]


def _rows(utc_day: date, site: str) -> list[dict]:
    p = VDIR / "fc" / f"{utc_day:%Y%m%d}.jsonl"
    if not p.exists():
        return []
    st = p.stat()
    key = (str(p), site)
    with _lock:
        hit = _file_cache.get(key)
        if hit and hit[0] == (st.st_mtime_ns, st.st_size):
            return hit[1]
    needle = '"site": ' + json.dumps(site)
    out = []
    with open(p) as f:
        for line in f:
            if needle in line:
                r = json.loads(line)
                if r["site"] == site:
                    out.append(r)
    with _lock:
        if len(_file_cache) > 64:
            _file_cache.clear()
        _file_cache[key] = ((st.st_mtime_ns, st.st_size), out)
    return out


def _ground() -> tuple[dict, dict, dict]:
    from cynowcast.verify.report import _aws, _netatmo, synop_wet
    with _lock:
        if time.time() - _ground_cache["t"] < 300:
            return _ground_cache["syn"], _ground_cache["na"], _ground_cache["aws"]
    syn, na, aws = synop_wet(), _netatmo(), _aws()
    with _lock:
        _ground_cache.update(t=time.time(), syn=syn, na=na, aws=aws)
    return syn, na, aws


def _ground_series(src: str, key: str, a: float, b: float, syn: dict, na: dict, aws: dict) -> list[dict]:
    if src == "synop":
        out = []
        for (sid, t), wet in syn.items():
            if sid == key:
                ts = datetime.fromisoformat(t).timestamp()
                if a <= ts <= b:
                    out.append({"t": t, "wet": bool(wet)})
        return sorted(out, key=lambda x: x["t"])
    s = (na if src == "na" else aws).get(key)
    if s is None:
        return []
    w = s[(s[:, 0] >= a) & (s[:, 0] <= b)]
    return [{"t": datetime.fromtimestamp(float(t), timezone.utc).isoformat(), "mm": round(float(v), 2)} for t, v in w]


def query(site: str, day: str) -> dict:
    from cynowcast.verify.report import truth
    if not DATE_RE.match(day):
        raise ValueError("tarih YYYY-AA-GG olmalı")
    known = {s["id"]: s for s in sites()}
    if site not in known:
        raise KeyError(site)
    d = date.fromisoformat(day)
    start = datetime(d.year, d.month, d.day, tzinfo=TZ)
    end = start + timedelta(days=1)
    s_utc, e_utc = start.astimezone(timezone.utc), (end + timedelta(minutes=70)).astimezone(timezone.utc)
    rows = []
    u = s_utc.date()
    while u <= e_utc.date():
        rows += _rows(u, site)
        u += timedelta(days=1)
    rows = sorted({r["t0"]: r for r in rows}.values(), key=lambda r: r["t0"])  # aynı t0 iki kez yazılmışsa sonuncusu

    radar = []
    fcs = []
    for r in rows:
        t0 = datetime.fromisoformat(r["t0"])
        if s_utc <= t0 <= e_utc:
            radar.append({"t": r["t0"], "p": r["P"][0], "mm": r["q50"][0]})
        if start <= t0 < end:
            fcs.append(r)

    src = known[site]["src"]
    gsrc, gkey = (("synop", "17510") if src == "girne" else (src, site.split(":", 1)[1]))
    syn, na, aws = _ground()
    ground = _ground_series(gsrc, gkey, start.timestamp() - 3600, end.timestamp() + 3600, syn, na, aws)
    glabel = {"synop": "Girne meteoroloji istasyonu (saatlik rapor)" if src == "girne" else "istasyonun saatlik raporu",
              "aws": "istasyonun yağış ölçeri (10 dk)", "na": "Netatmo yağış ölçeri"}[gsrc]

    radar_t = [datetime.fromisoformat(x["t"]).timestamp() for x in radar]
    out_fc = []
    cnt = {"hit": 0, "miss": 0, "false": 0, "dry": 0, "unknown": 0}
    for r in fcs:
        t0 = datetime.fromisoformat(r["t0"])
        a, b = t0.timestamp(), t0.timestamp() + 3600
        rp = [x["p"] for x, tt in zip(radar, radar_t) if a < tt <= b]
        radar_wet = (max(rp) >= RAIN_P) if len(rp) >= 3 else None
        y = truth(gsrc, gkey, t0, syn, na, aws)
        said = max(r["P"]) >= RAIN_P
        if y is None:
            res = "unknown"
        elif said:
            res = "hit" if y else "false"
        else:
            res = "miss" if y else "dry"
        cnt[res] += 1
        out_fc.append({"t0": r["t0"], "P": r["P"], "q50": r["q50"],
                       "cover": round(sum(r["obs"]) / len(r["obs"]), 2), "blend": r.get("blend"),
                       "ground_wet": y, "radar_wet": radar_wet, "result": res})
    return {"site": known[site], "date": day, "tz": "Europe/Nicosia",
            "start": start.isoformat(), "end": end.isoformat(), "lead_min": list(range(0, 61, 5)),
            "rain_p": RAIN_P, "forecasts": out_fc, "radar": radar,
            "ground": {"src": gsrc, "label": glabel, "obs": ground}, "counts": cnt}
