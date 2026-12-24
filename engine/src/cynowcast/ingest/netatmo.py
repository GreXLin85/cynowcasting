"""Netatmo herkese açık kişisel istasyonlarından yağış toplayıcı (Kıbrıs).

Kimlik bilgileri proje DIŞINDA: ~/.config/cynowcast/netatmo.env (chmod 600)
  NETATMO_CLIENT_ID, NETATMO_CLIENT_SECRET, NETATMO_ACCESS_TOKEN, NETATMO_REFRESH_TOKEN
Access token ~3 saatte bir yenilenir; Netatmo refresh token'ı da döndürür → dosyaya geri yazılır.

Çıktı: DATA_DIR/netatmo/YYYYMMDD.jsonl, ölçüm başına bir satır, (istasyon, rain_timeutc) tekil:
  {"sid": istasyon MAC'inin sha1 ilk 12 hanesi, "lat", "lon", "alt", "t": rain_timeutc (UTC epoch),
   "live": son ölçüm aralığındaki yağış (mm), "h1": son 60 dk (mm), "d1": son 24 sa (mm)}
MAC adresi gizlilik için saklanmaz.

Hata dayanıklılığı: karo başına 3 deneme (5xx/429/zaman aşımı); başarısız karo atlanır, diğerleri yazılır.
İstek sayısı: yalnızca yağış ölçerli karolar (6 saatte bir tam tarama ile yeni istasyon aranır).

Kullanım: uv run python -m cynowcast.ingest.netatmo loop | once
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from cynowcast.config import DATA_DIR

ENV = Path.home() / ".config/cynowcast/netatmo.env"
OUT = DATA_DIR / "netatmo"
API = "https://api.netatmo.com"
# Kıbrıs'ı 0.25° × 0.5° karolarla tarıyoruz: büyük kutularda API istasyonları seyreltiyor.
TILES = [(la, lo) for la in (34.5, 34.75, 35.0, 35.25, 35.5) for lo in (32.2, 32.7, 33.2, 33.7, 34.2)]
PERIOD_S = 300
FULL_SCAN_S = 6 * 3600  # yeni istasyonları bulmak için 6 saatte bir tüm karolar


def _env() -> dict:
    return {k: v.strip('"') for k, v in (l.split("=", 1) for l in ENV.read_text().split())}


def _save_env(e: dict) -> None:
    tmp = ENV.with_suffix(".tmp")
    tmp.write_text("".join(f'{k}="{v}"\n' for k, v in e.items()))
    tmp.chmod(0o600)
    tmp.replace(ENV)


def refresh(e: dict) -> dict:
    data = urllib.parse.urlencode(dict(grant_type="refresh_token", refresh_token=e["NETATMO_REFRESH_TOKEN"],
                                       client_id=e["NETATMO_CLIENT_ID"], client_secret=e["NETATMO_CLIENT_SECRET"])).encode()
    js = json.load(urllib.request.urlopen(urllib.request.Request(f"{API}/oauth2/token", data=data), timeout=60))
    e["NETATMO_ACCESS_TOKEN"], e["NETATMO_REFRESH_TOKEN"] = js["access_token"], js["refresh_token"]
    e["NETATMO_EXPIRES_AT"] = str(int(time.time()) + int(js.get("expires_in", 10800)))
    _save_env(e)
    return e


def _get(e: dict, la: float, lo: float) -> list:
    u = f"{API}/api/getpublicdata?" + urllib.parse.urlencode(dict(lat_sw=la, lon_sw=lo, lat_ne=la + 0.25, lon_ne=lo + 0.5, filter="false"))
    req = urllib.request.Request(u, headers={"Authorization": "Bearer " + e["NETATMO_ACCESS_TOKEN"]})
    return json.load(urllib.request.urlopen(req, timeout=60))["body"]


def _tile_of(lat: float, lon: float):
    for la, lo in TILES:
        if la <= lat < la + 0.25 and lo <= lon < lo + 0.5:
            return (la, lo)
    return None


def active_tiles() -> list:
    """Yağış ölçerli istasyon bulunan karolar (son iki günün kayıtlarından). Boşsa tüm karolar."""
    tiles = set()
    for p in sorted(OUT.glob("*.jsonl"))[-2:]:
        for line in p.read_text().splitlines():
            r = json.loads(line)
            t = _tile_of(r["lat"], r["lon"])
            if t:
                tiles.add(t)
    return sorted(tiles) or list(TILES)


def _get_retry(e: dict, la: float, lo: float) -> tuple[dict, list | None]:
    """Karo başına 3 deneme; 401/403'te token yenilenir. Başarısızsa None (tur devam eder)."""
    for attempt in range(3):
        try:
            return e, _get(e, la, lo)
        except urllib.error.HTTPError as err:
            if err.code in (401, 403):
                e = refresh(e)
                continue
            if err.code not in (500, 502, 503, 504, 429):
                raise
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(5 * (attempt + 1))
    return e, None


def poll(e: dict, tiles: list) -> tuple[list[dict], int]:
    if int(e.get("NETATMO_EXPIRES_AT", 0)) - time.time() < 600:
        e = refresh(e)
    recs, failed = {}, 0
    for la, lo in tiles:
        e, body = _get_retry(e, la, lo)
        if body is None:
            failed += 1
            continue
        for s in body:
            for mv in s["measures"].values():
                if "rain_timeutc" not in mv:
                    continue
                lon, lat = s["place"]["location"]
                sid = hashlib.sha1(s["_id"].encode()).hexdigest()[:12]
                recs[sid] = dict(sid=sid, lat=round(lat, 4), lon=round(lon, 4), alt=s["place"].get("altitude"),
                                 t=mv["rain_timeutc"], live=mv.get("rain_live"), h1=mv.get("rain_60min"), d1=mv.get("rain_24h"))
        time.sleep(1.0)
    return list(recs.values()), failed


def write(recs: list[dict], seen: set) -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    n = 0
    for r in recs:
        key = (r["sid"], r["t"])
        if key in seen or r["t"] is None:
            continue
        seen.add(key)
        day = datetime.fromtimestamp(r["t"], timezone.utc).strftime("%Y%m%d")
        with open(OUT / f"{day}.jsonl", "a") as f:
            f.write(json.dumps(r) + "\n")
        n += 1
    return n


def _load_seen() -> set:
    seen = set()
    for p in sorted(OUT.glob("*.jsonl"))[-2:]:
        for line in p.read_text().splitlines():
            r = json.loads(line)
            seen.add((r["sid"], r["t"]))
    return seen


def main(mode: str) -> None:
    seen = _load_seen()
    last_full = 0.0
    while True:
        t = time.time()
        full = t - last_full > FULL_SCAN_S or mode == "once"
        tiles = list(TILES) if full else active_tiles()
        try:
            recs, failed = poll(_env(), tiles)
            n = write(recs, seen)
            if full and failed == 0:
                last_full = t
            print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} karo {len(tiles)}{' (tam tarama)' if full else ''} "
                  f"başarısız {failed} istasyon {len(recs)} yeni ölçüm {n}", flush=True)
        except Exception as err:  # noqa: BLE001
            print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} HATA {type(err).__name__}: {err}", flush=True)
        if mode == "once":
            return
        time.sleep(max(30, PERIOD_S - (time.time() - t)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "once")
