"""Telegram botu (@cynowcastbot): yağmur uyarıları + Telegram'dan yağış bildirimi.

  python -m cynowcast.notify.telegram loop      (servis: cynowcast-telegram)

Kimlik: ~/.config/cynowcast/telegram.env → TELEGRAM_TOKEN, TELEGRAM_USERNAME (proje dışında, chmod 600).
Yalnızca TELEGRAM_USERNAME kullanıcısı kabul edilir; ilk /start mesajında sohbet kimliği kaydedilir.
Durum: data/notify/telegram.json (offset, chat_id, uyarı konumu, uyarı epizodu).

Uyarılar yerel API'nin (/v1/forecast) ürettiği olaylardan çıkar — arayüzle aynı metin ve eşikler (ADR-004):
  kuru → başlangıç olayı (P ≥ 0.5) ≤ LEAD_MAX dk içinde       : "Yağmur ~15 dk içinde başlıyor"
  uyarıldı → başlangıç ≥ SHIFT_MIN dk kaydı                   : bir kez güncelleme
  uyarıldı → 2 üründür başlangıç yok ve P < P_KEEP (ETA geçti): "beklenti kalktı"
"Şimdi yağıyor" = şimdiye kaydırılmış tahmin VEYA son radar taraması (API p_radar) ≥ 0.5.
  kuru/uyarıldı → şimdi yağıyor (önceden uyarı yoksa)        : "Yağmur başladı"
  yağıyor → durma olayı ≤ LEAD_MAX dk                         : "~10 dk içinde diniyor"
  "diniyor" dendi ama bitiş ≥ SHIFT_MIN kaydı / kalktı        : "beklenenden uzun sürüyor" (EXP-018)
  "diniyor" dendi, ara verdi, yeniden başlangıç görünüyor     : "yeniden başlıyor"
  tahmin şiddeti söylenen sınıfın üstüne (≥ orta) çıktı       : "kuvvetleniyor"
  yağıyor → 2 üründür kuru                                    : kuru (yeni uyarı için ≥ COOLDOWN_MIN kuru beklenir)
  veri yok ≥ NODATA_MIN dk                                    : bir kez "uyarı veremiyorum"
Her uyarının altında "Yağmur başladı / Yağmadı" düğmeleri → verify/user_reports (doğrulama).
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from cynowcast.config import DATA_DIR, GIRNE

ENV = Path(os.path.expanduser("~/.config/cynowcast/telegram.env"))
STATE = DATA_DIR / "notify" / "telegram.json"
API = "http://127.0.0.1:8000"
TZ = ZoneInfo("Europe/Nicosia")
LEAD_MAX = 30          # dk — bundan uzak başlangıç/bitiş için uyarı yok
SHIFT_MIN = 15         # dk — ETA bu kadar kayarsa bir kez güncelle
COOLDOWN_MIN = 20      # dk — yağış bittikten sonra yeni "başlıyor" uyarısı için kuru süre
NODATA_MIN = 45        # dk
P_RAIN = 0.5           # son taramada çevrede yağış oranı — "yağıyor" sayılır
P_KEEP = 0.35          # en yüksek olasılık bunun üstündeyse uyarı iptal edilmez (belirsiz)
EXPIRE_MIN = 30        # dk — belirsiz kalsa da ETA'dan bu kadar sonra uyarı kapanır
GAP_MIN = 15           # dk — yağış sürerken iki mesaj arası en az süre
LOC_FRESH_MIN = 15     # dk — paylaşılan anlık konum bildirimlerde bu süre geçerli
ASK_AFTER_MIN = 10     # dk — tahmin edilen başlama/bitiş saatinden sonra "başladı mı / dindi mi" sorusu
ASK_STALE_MIN = 60     # dk — bundan geç kalmış soru sorulmaz (ör. servis kapalıydı)
THUNDER_NEAR_KM = 40   # km — uyarıya "şimşek var" satırı (son 30 dk)
THUNDER_ALERT_KM = 20  # km — ayrı "yakınında şimşek" uyarısı (son 20 dk)
THUNDER_GAP_MIN = 60   # dk — ayrı şimşek uyarıları arası en az süre
ALERTS = DATA_DIR / "notify" / "alerts.jsonl"
log = logging.getLogger("telegram")

KINDS = [("dry", "Yağmur yok"), ("rain", "Yağıyor"), ("start", "Başladı"), ("stop", "Durdu"),
         ("lighter", "Hafifledi"), ("heavier", "Şiddetlendi"), ("stopping", "Diniyor")]
INTENSITY = [("drizzle", "Çisenti"), ("light", "Hafif"), ("moderate", "Orta"), ("heavy", "Sağanak")]
WHEN = [("0", "Şimdi"), ("5", "~5 dk önce"), ("10", "~10 dk"), ("15", "~15 dk"), ("20", "~20 dk"),
        ("30", "~30 dk"), ("45", "~45 dk"), ("60", "~1 sa"), ("x", "Bilmiyorum")]
LABEL = dict(KINDS) | dict(INTENSITY)
MAIN_KB = {"keyboard": [[{"text": "🌧 Durum"}, {"text": "📝 Bildir"}],
                        [{"text": "📍 Konumumu gönder", "request_location": True}]],
           "resize_keyboard": True, "is_persistent": True}


# ---------------------------------------------------------------- yardımcılar
def _env() -> dict:
    out = {}
    for line in ENV.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def load_state() -> dict:
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    s.setdefault("offset", 0)
    s.setdefault("chat_id", None)
    s.setdefault("loc", {"lat": GIRNE[0], "lon": GIRNE[1], "name": "Girne"})
    s.setdefault("alerts", True)
    s.setdefault("ep", {"state": "dry"})
    s.setdefault("pending", {})
    return s


def save_state(s: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, ensure_ascii=False, indent=1))
    tmp.replace(STATE)


def _clock(t: datetime) -> str:
    return t.astimezone(TZ).strftime("%H:%M")


def _r5(x: float) -> int:
    return max(5, int(5 * round(x / 5)))


def _t0(fc: dict) -> datetime:
    return datetime.fromisoformat(fc["t0"])


def _start(fc: dict) -> dict | None:
    return next((e for e in fc.get("events") or [] if e["kind"] == "start"), None)


def _stop(fc: dict) -> dict | None:
    return next((e for e in fc.get("events") or [] if e["kind"] == "stop"), None)


def _eta(fc: dict, ev: dict, now: datetime) -> tuple[float, datetime]:
    """Olay dakikaları seri başlangıcına (= şimdi, API veri yaşı kadar kaydırır) görelidir."""
    return float(ev["likely"]), now + timedelta(minutes=float(ev["likely"]))


def _duration(fc: dict, start: dict, now: datetime) -> str:
    """Başlangıçtan sonraki durma olayı 60 dk'lık seri içindeyse süre + bitiş saati; değilse 'dinmesi beklenmiyor'."""
    stop = next((e for e in fc.get("events") or [] if e["kind"] == "stop" and e["likely"] is not None
                 and e["likely"] > start["likely"]), None)
    if stop is None:
        return "1 saatlik tahmin süresi içinde dinmesi beklenmiyor."
    dur = stop["likely"] - start["likely"]
    end = now + timedelta(minutes=float(stop["likely"]))
    return f"~{_r5(dur)} dk sürmesi, saat {_clock(end)} civarı bitmesi bekleniyor."


def _cls(fc: dict) -> str:
    return (fc.get("peak_class") or "hafif")


RANK = {"çisenti": 0, "hafif": 1, "orta": 2, "kuvvetli": 3}


def _rank(fc: dict) -> int:
    """Tahmin ve son radar taramasındaki şiddet sınıflarının büyüğü."""
    return max(RANK.get(fc.get("peak_class"), 1), RANK.get(fc.get("radar_class"), 0))


def _name(rank: int) -> str:
    return {v: k for k, v in RANK.items()}[rank]


# ---------------------------------------------------------------- uyarı kararı (saf fonksiyon)
def _thunder(lt: dict | None) -> str:
    if lt and lt.get("nearest_km") is not None and lt["nearest_km"] <= THUNDER_NEAR_KM:
        return f"\n⚡ Çevrede şimşek var (en yakın ~{lt['nearest_km']} km) — gök gürültülü sağanak olabilir."
    return ""


def decide(ep: dict, fc: dict, now: datetime, lt: dict | None = None) -> tuple[dict, str | None, bool, str | None]:
    """ep: epizod durumu; fc: /v1/forecast yanıtı; lt: lightning.near() (son 30 dk, 60 km).
    Dönüş: (yeni ep, mesaj | None, doğrulama düğmeleri?, tür | None).
    Tür: start | update | cancel | started | stopping | stopped | continuing | resume | heavier | nodata | back."""
    ep = dict(ep)
    st = ep.get("state", "dry")
    if fc.get("status") == "no_data":
        since = ep.get("nodata_since") or now.isoformat()
        ep["nodata_since"] = since
        if not ep.get("nodata_sent") and now - datetime.fromisoformat(since) >= timedelta(minutes=NODATA_MIN):
            ep["nodata_sent"] = True
            return ep, "⚠️ Radar verisi gelmiyor; şu an yağmur uyarısı veremiyorum. Bu, yağmur olmadığı anlamına gelmez.", False, "nodata"
        return ep, None, False, None
    if ep.pop("nodata_sent", None):
        ep.pop("nodata_since", None)
        msg_back = "✅ Radar verisi yeniden geliyor, uyarılar devam ediyor."
    else:
        ep.pop("nodata_since", None)
        msg_back = None

    raining = bool(fc.get("raining_now")) or (fc.get("p_radar") or 0.0) >= P_RAIN
    start, stop = _start(fc), _stop(fc)
    msg, buttons, kind = None, False, None

    if st in ("dry", "alerted") and raining:
        ep = {"state": "raining", "since": now.isoformat(), "dry_count": 0,
              "told": ep.get("told", 1) if st == "alerted" else _rank(fc), "msg_t": ep.get("msg_t")}
        if st == "dry":
            end = "Kısa süreli olabilir." if not fc.get("raining_now") else "1 saat içinde dinmesi beklenmiyor."
            if fc.get("raining_now") and stop and stop["likely"] is not None:
                eta = _eta(fc, stop, now)[1]
                end = f"Saat {_clock(eta)} civarı dinmesi bekleniyor."
                if stop["likely"] <= LEAD_MAX:
                    ep["stop_sent"], ep["stop_eta"] = True, eta.isoformat()
            msg = f"🌧 {_name(_rank(fc)).capitalize()} yağmur başladı (radar). {end}" + _thunder(lt)
            buttons, kind = True, "started"
    elif st == "dry":
        cool_ok = not ep.get("dry_since") or now - datetime.fromisoformat(ep["dry_since"]) >= timedelta(minutes=COOLDOWN_MIN) \
            or _rank(fc) >= 2  # orta/kuvvetli yağış için bekleme yok
        if start and start["likely"] is not None and start["likely"] <= LEAD_MAX and cool_ok:
            m, eta = _eta(fc, start, now)
            lo, hi = start.get("earliest"), start.get("latest")
            rng = f" (aralık {_r5(lo)}–{_r5(hi)} dk)" if lo is not None and hi is not None and hi - lo >= 5 else ""
            msg = (f"🌧 Yağmur ~{_r5(m)} dk içinde başlıyor, saat {_clock(eta)} civarı{rng}.\n"
                   f"{_duration(fc, start, now)}\n"
                   f"{_cls(fc).capitalize()} yağmur · olasılık en çok %{int(round(fc.get('max_p', 0) * 100))}"
                   + _thunder(lt))
            buttons, kind = True, "start"
            ep = {"state": "alerted", "eta": eta.isoformat(), "alert_t": now.isoformat(), "miss_count": 0, "told": _rank(fc)}
    elif st == "alerted":
        eta = datetime.fromisoformat(ep["eta"])
        if start and start["likely"] is not None:
            ep["miss_count"] = 0
            _, new_eta = _eta(fc, start, now)
            if not ep.get("updated") and abs((new_eta - eta).total_seconds()) / 60 >= SHIFT_MIN:
                ep["updated"] = True
                ep["eta"] = new_eta.isoformat()
                msg = (f"🔄 Güncelleme: yağmur şimdi saat {_clock(new_eta)} civarı bekleniyor "
                       f"(~{_r5((new_eta - now).total_seconds() / 60)} dk). {_duration(fc, start, now)}")
                kind = "update"
                ep["told"] = max(ep.get("told", 1), _rank(fc))
        elif fc.get("max_p", 0) >= P_KEEP and now < eta + timedelta(minutes=EXPIRE_MIN):
            pass  # belirsiz: ne iptal ne yeni uyarı
        else:
            ep["miss_count"] = ep.get("miss_count", 0) + 1
            if ep["miss_count"] >= 2 and now >= eta - timedelta(minutes=5):
                msg = "🌤 Yağmur beklentisi ortadan kalktı; şu an radarda yaklaşan yağış görünmüyor."
                buttons, kind = True, "cancel"
                ep = {"state": "dry", "dry_since": now.isoformat()}
            elif ep["miss_count"] >= 3:
                msg, kind = "🌤 Yağmur beklentisi ortadan kalktı.", "cancel"
                ep = {"state": "dry", "dry_since": now.isoformat()}
    elif st == "raining":
        quiet = not ep.get("msg_t") or now - datetime.fromisoformat(ep["msg_t"]) >= timedelta(minutes=GAP_MIN)
        stop_ok = stop is not None and stop["likely"] is not None
        if raining:
            ep["dry_count"] = 0
            if _rank(fc) >= 2 and _rank(fc) > ep.get("told", 1):
                end = f"Saat {_clock(_eta(fc, stop, now)[1])} civarı dinmesi bekleniyor." if stop_ok else \
                    "1 saatlik tahmin süresi içinde dinmesi beklenmiyor."
                seen = RANK.get(fc.get("radar_class"), 0) >= _rank(fc)
                what = f"radar {_name(_rank(fc))} şiddette yağış görüyor" if seen else f"{_name(_rank(fc))} şiddete çıkması bekleniyor"
                msg, kind = f"⛈ Yağmur kuvvetleniyor: {what}.\n{end}" + _thunder(lt), "heavier"
                ep["told"] = _rank(fc)
                ep.pop("stop_sent", None)
                if stop_ok:  # bitiş de söylendi; kayarsa "uzun sürüyor" denir
                    ep["stop_sent"], ep["stop_eta"] = True, _eta(fc, stop, now)[1].isoformat()
            elif not ep.get("stop_sent"):
                if stop_ok and stop["likely"] <= LEAD_MAX:
                    m, eta = _eta(fc, stop, now)
                    ep["stop_sent"] = True
                    ep["stop_eta"] = eta.isoformat()
                    msg, kind = f"🌤 Yağmur ~{_r5(m)} dk içinde diniyor, saat {_clock(eta)} civarı.", "stopping"
            elif quiet:
                new = _eta(fc, stop, now)[1] if stop_ok else None
                if new is None:
                    ep.pop("stop_sent")
                    msg, kind = "🔄 Yağmur beklenenden uzun sürüyor; 1 saat içinde dinmesi beklenmiyor.", "continuing"
                elif stop["likely"] > 5 and (new - datetime.fromisoformat(ep["stop_eta"])).total_seconds() / 60 >= SHIFT_MIN:
                    ep["stop_eta"] = new.isoformat()
                    msg, kind = f"🔄 Yağmur beklenenden uzun sürüyor; şimdi saat {_clock(new)} civarı dinmesi bekleniyor.", "continuing"
                elif now - datetime.fromisoformat(ep["stop_eta"]) >= timedelta(minutes=GAP_MIN):
                    ep["stop_eta"] = new.isoformat()
                    msg, kind = "🔄 Yağmur hâlâ sürüyor; birazdan dinmesi bekleniyor.", "continuing"
        elif start and start["likely"] is not None and start["likely"] <= LEAD_MAX:
            ep["dry_count"] = 0  # kısa ara
            if ep.get("stop_sent") and quiet:
                m, eta = _eta(fc, start, now)
                ep.pop("stop_sent")
                ep["told"] = max(ep.get("told", 1), _rank(fc))
                msg = (f"🌧 Yağmur bitmedi: ~{_r5(m)} dk içinde yeniden başlıyor, saat {_clock(eta)} civarı.\n"
                       f"{_duration(fc, start, now)}" + _thunder(lt))
                kind = "resume"
        else:
            ep["dry_count"] = ep.get("dry_count", 0) + 1
            if ep["dry_count"] >= 2:
                if not ep.get("stop_sent"):
                    msg, kind = "🌤 Yağmur dindi (radar).", "stopped"
                ep = {"state": "dry", "dry_since": now.isoformat()}
    if msg and ep.get("state") == "raining":
        ep["msg_t"] = now.isoformat()
    if msg_back:
        msg = msg_back if msg is None else f"{msg_back}\n{msg}"
        kind = kind or "back"
    return ep, msg, buttons, kind


def due_asks(asks: list[dict], now: datetime, reports: list[dict]) -> tuple[list[dict], list[dict]]:
    """Zamanı gelen soruları ayır. Soru zamanından önce, `since` sonrası ilgili bir bildirim varsa soru düşer.
    Dönüş: (sorulacaklar, kalanlar)."""
    rel = {"start": {"start", "rain", "dry", "heavier", "lighter", "stopping"}, "stop": {"stop", "dry", "rain", "stopping"}}
    ask, keep = [], []
    for a in asks:
        since = datetime.fromisoformat(a["since"])
        answered = any(r["kind"] in rel[a["type"]] and datetime.fromisoformat(r["t_report"]) >= since for r in reports)
        if answered:
            continue
        if now >= datetime.fromisoformat(a["at"]):
            if now - datetime.fromisoformat(a["at"]) <= timedelta(minutes=ASK_STALE_MIN):
                ask.append(a)
        else:
            keep.append(a)
    return ask, keep


# ---------------------------------------------------------------- Telegram
class Bot:
    def __init__(self):
        env = _env()
        self.url = f"https://api.telegram.org/bot{env['TELEGRAM_TOKEN']}"
        self.user = env.get("TELEGRAM_USERNAME", "").lower().lstrip("@")
        self.s = load_state()
        self.last_t0 = None
        self.last_check = 0.0

    def call(self, method: str, http_timeout: float = 30, **params):
        r = requests.post(f"{self.url}/{method}", json=params, timeout=http_timeout)
        d = r.json()
        if not d.get("ok"):
            log.warning("telegram %s: %s", method, d.get("description"))
        return d.get("result")

    def send(self, text: str, kb: dict | None = None):
        if not self.s["chat_id"]:
            return None
        return self.call("sendMessage", chat_id=self.s["chat_id"], text=text, reply_markup=kb or MAIN_KB)

    # ---- tahmin
    def forecast(self) -> dict | None:
        loc = self.s["loc"]
        try:
            r = requests.get(f"{API}/v1/forecast", params={"lat": loc["lat"], "lon": loc["lon"]}, timeout=20)
            return r.json() if r.ok else None
        except requests.RequestException:
            return None

    def status_text(self, fc: dict | None) -> str:
        if not fc:
            return "Tahmin şu an alınamıyor."
        bars = fc.get("bars") or []
        blocks = "▁▂▃▄▅▆▇█"
        spark = "".join(blocks[min(7, int(b["p"] * 8))] for b in bars)
        age = fc.get("data_age_min")
        lines = [f"📍 {self.s['loc']['name']}", f"*{fc['headline']}*"]
        if fc.get("subline"):
            lines.append(fc["subline"])
        if spark:
            lines.append(f"Şimdi {spark} 60 dk  (olasılık)")
        if age is not None:
            lines.append(f"Radar {round(age)} dk önce · güven: {fc.get('confidence') or '—'}")
        return "\n".join(lines)

    def check_alerts(self):
        meta = DATA_DIR / "products" / "latest" / "meta.json"
        try:
            t0 = json.loads(meta.read_text())["t0"]
        except Exception:
            t0 = None
        now = datetime.now(timezone.utc)
        same = t0 == self.last_t0
        if same and time.time() - self.last_check < 600:
            return
        self.last_check = time.time()
        fc = self.forecast()
        if fc is None:
            return
        if same and fc.get("status") != "no_data":
            return  # sayaçlar yalnızca yeni üründe ilerler; aynı ürün yalnızca veri kesintisi için yoklanır
        self.last_t0 = t0
        loc = self.s["loc"]
        try:
            from cynowcast.lightning import near
            lt = near(loc["lat"], loc["lon"], now)
        except Exception:
            lt = None
        ep, msg, buttons, kind = decide(self.s["ep"], fc, now, lt)
        self.s["ep"] = ep
        if msg and self.s["alerts"] and self.s["chat_id"]:
            kb = {"inline_keyboard": [[{"text": "✅ Yağmur başladı", "callback_data": "q:start"},
                                       {"text": "❌ Yağmıyor", "callback_data": "q:dry"}]]} if buttons else None
            self.send(msg, kb)
            log.info("uyarı: %s", msg.replace("\n", " | "))
            self.log_alert(kind, ep, fc, now, msg)
            self.schedule(kind, ep, now)
        self.thunder_check(now)
        save_state(self.s)

    def log_alert(self, kind: str | None, ep: dict, fc: dict, now: datetime, msg: str):
        loc = self.s["loc"]
        rec = {"t": now.isoformat(), "kind": kind, "eta": ep.get("eta") if kind in ("start", "update") else ep.get("stop_eta"),
               "lat": loc["lat"], "lon": loc["lon"], "max_p": fc.get("max_p"), "peak_class": fc.get("peak_class"),
               "t0": fc.get("t0"), "msg": msg}
        ALERTS.parent.mkdir(parents=True, exist_ok=True)
        with ALERTS.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def schedule(self, kind: str | None, ep: dict, now: datetime):
        asks = self.s.setdefault("asks", [])
        if kind == "start":
            at = datetime.fromisoformat(ep["eta"]) + timedelta(minutes=ASK_AFTER_MIN)
            asks[:] = [a for a in asks if a["type"] != "start"] + [{"type": "start", "at": at.isoformat(), "since": now.isoformat()}]
        elif kind == "update":
            at = datetime.fromisoformat(ep["eta"]) + timedelta(minutes=ASK_AFTER_MIN)
            for a in asks:
                if a["type"] == "start":
                    a["at"] = at.isoformat()
        elif kind == "cancel":
            asks[:] = [a for a in asks if a["type"] != "start"]
        elif kind == "started":
            asks.append({"type": "start", "at": (now + timedelta(minutes=ASK_AFTER_MIN)).isoformat(), "since": now.isoformat()})
            if ep.get("stop_sent"):
                at = datetime.fromisoformat(ep["stop_eta"]) + timedelta(minutes=ASK_AFTER_MIN)
                asks.append({"type": "stop", "at": at.isoformat(), "since": now.isoformat()})
        elif kind in ("continuing", "resume", "heavier"):
            asks[:] = [a for a in asks if a["type"] != "stop"]  # bitiş değişti; eski "dindi mi?" sorusu düşer
            if ep.get("stop_sent"):
                at = datetime.fromisoformat(ep["stop_eta"]) + timedelta(minutes=ASK_AFTER_MIN)
                asks.append({"type": "stop", "at": at.isoformat(), "since": now.isoformat()})
        elif kind == "stopping":
            at = datetime.fromisoformat(ep["stop_eta"]) + timedelta(minutes=ASK_AFTER_MIN)
            asks.append({"type": "stop", "at": at.isoformat(), "since": now.isoformat()})
        elif kind == "stopped":
            asks.append({"type": "stop", "at": (now + timedelta(minutes=2)).isoformat(), "since": now.isoformat()})

    def process_asks(self):
        asks = self.s.get("asks") or []
        if not asks or not self.s["chat_id"] or not self.s["alerts"]:
            return
        from cynowcast.verify import user_reports
        now = datetime.now(timezone.utc)
        ask, keep = due_asks(asks, now, user_reports.load()[-50:])
        self.s["asks"] = keep
        for a in ask:
            if a["type"] == "start":
                kb = [[{"text": "Şimdi başladı", "callback_data": "w:start:0"},
                       {"text": "~10 dk önce", "callback_data": "w:start:10"},
                       {"text": "~20 dk önce", "callback_data": "w:start:20"}],
                      [{"text": "~30 dk önce", "callback_data": "w:start:30"},
                       {"text": "Henüz yağmıyor", "callback_data": "k:dry"},
                       {"text": "Bilmiyorum", "callback_data": "w:start:x"}]]
                self.send("❓ Yağmur başladı mı? Başladıysa yaklaşık ne zaman?", {"inline_keyboard": kb})
            else:
                kb = [[{"text": "Şimdi dindi", "callback_data": "w:stop:0"},
                       {"text": "~10 dk önce", "callback_data": "w:stop:10"},
                       {"text": "~20 dk önce", "callback_data": "w:stop:20"}],
                      [{"text": "Hâlâ yağıyor", "callback_data": "k:rain"},
                       {"text": "Bilmiyorum", "callback_data": "w:stop:x"}]]
                self.send("❓ Yağmur dindi mi? Dindiyse yaklaşık ne zaman?", {"inline_keyboard": kb})
            log.info("soru: %s", a["type"])
        save_state(self.s)

    def thunder_check(self, now: datetime):
        """Ayrı uyarı: son 20 dk'da THUNDER_ALERT_KM içinde şimşek (en çok saatte bir)."""
        last = self.s.get("thunder_t")
        if last and now - datetime.fromisoformat(last) < timedelta(minutes=THUNDER_GAP_MIN):
            return
        try:
            from cynowcast.lightning import near
            lt = near(self.s["loc"]["lat"], self.s["loc"]["lon"], now, window_min=20, radius_km=THUNDER_ALERT_KM)
        except Exception:
            return
        if lt and lt["nearest_km"] is not None and self.s["alerts"] and self.s["chat_id"]:
            self.s["thunder_t"] = now.isoformat()
            msg = f"⚡ Yakınında şimşek: en yakın ~{lt['nearest_km']} km (son 20 dk). Gök gürültülü sağanak olabilir; açık alanda dikkat."
            self.send(msg)
            log.info("uyarı: %s", msg)
            self.log_alert("thunder", {}, {}, now, msg)

    # ---- bildirim
    def report_loc(self) -> tuple[float, float]:
        lt = self.s.get("live_loc")
        if lt and time.time() - lt["ts"] < LOC_FRESH_MIN * 60:
            return lt["lat"], lt["lon"]
        return self.s["loc"]["lat"], self.s["loc"]["lon"]

    def record(self, kind: str, when: int | None = 0, intensity: str | None = None) -> str:
        from cynowcast.verify import user_reports
        lat, lon = self.report_loc()
        rec = user_reports.record(lat, lon, kind, when, intensity, note="telegram")
        return rec["id"]

    def confirm(self, rid: str, kind: str, when: int | None, intensity: str | None, edit: dict | None = None):
        txt = f"✅ Kaydedildi: {LABEL[kind]}"
        if intensity:
            txt += f" ({LABEL[intensity].lower()})"
        if kind in ("start", "stop"):
            txt += ", zaman bilinmiyor" if when is None else (", şimdi" if when == 0 else f", yaklaşık {when} dk önce")
        txt += ". Teşekkürler!"
        kb = {"inline_keyboard": [[{"text": "↩️ Geri al", "callback_data": f"u:{rid}"}]]}
        if edit:
            self.call("editMessageText", chat_id=edit["chat"]["id"], message_id=edit["message_id"], text=txt, reply_markup=kb)
        else:
            self.send(txt, kb)

    def on_callback(self, cq: dict):
        data, msg = cq.get("data", ""), cq.get("message")
        self.call("answerCallbackQuery", callback_query_id=cq["id"])
        parts = data.split(":")
        if parts[0] == "q":  # uyarı altındaki hızlı düğmeler
            rid = self.record(parts[1], 0)
            self.confirm(rid, parts[1], 0, None)
        elif parts[0] == "k":  # bildirim akışı: tür seçildi
            kind = parts[1]
            if kind == "rain":
                kb = [[{"text": t, "callback_data": f"i:{v}"} for v, t in INTENSITY]]
                self.call("editMessageText", chat_id=msg["chat"]["id"], message_id=msg["message_id"],
                          text="Ne kadar şiddetli?", reply_markup={"inline_keyboard": kb})
            elif kind in ("start", "stop"):
                rows = [WHEN[i:i + 3] for i in range(0, len(WHEN), 3)]
                kb = [[{"text": t, "callback_data": f"w:{kind}:{v}"} for v, t in row] for row in rows]
                q = "Ne zaman başladı?" if kind == "start" else "Ne zaman durdu?"
                self.call("editMessageText", chat_id=msg["chat"]["id"], message_id=msg["message_id"],
                          text=q, reply_markup={"inline_keyboard": kb})
            else:
                rid = self.record(kind, 0)
                self.confirm(rid, kind, 0, None, edit=msg)
        elif parts[0] == "i":
            rid = self.record("rain", 0, parts[1])
            self.confirm(rid, "rain", 0, parts[1], edit=msg)
        elif parts[0] == "w":
            when = None if parts[2] == "x" else int(parts[2])
            rid = self.record(parts[1], when)
            self.confirm(rid, parts[1], when, None, edit=msg)
        elif parts[0] == "u":
            from cynowcast.verify import user_reports
            ok = user_reports.delete(parts[1])
            self.call("editMessageText", chat_id=msg["chat"]["id"], message_id=msg["message_id"],
                      text="↩️ Bildirim geri alındı." if ok else "Bildirim bulunamadı.")

    def ask_report(self):
        rows = [KINDS[i:i + 3] for i in range(0, len(KINDS), 3)]
        kb = [[{"text": t, "callback_data": f"k:{k}"} for k, t in row] for row in rows]
        self.send("Şu an hava nasıl?", {"inline_keyboard": kb})

    def on_message(self, m: dict):
        txt = (m.get("text") or "").strip()
        low = txt.lower()
        if m.get("location"):
            la, lo = m["location"]["latitude"], m["location"]["longitude"]
            self.s["live_loc"] = {"lat": la, "lon": lo, "ts": time.time()}
            self.s["loc"] = {"lat": round(la, 4), "lon": round(lo, 4), "name": "Paylaştığın konum"}
            self.s["ep"] = {"state": "dry"}
            self.last_t0 = None
            self.send("📍 Konum güncellendi: uyarılar ve bildirimler artık bu noktaya göre.")
        elif low.startswith("/start"):
            self.send("Merhaba! Ben cynowcast. Konumunda yağmur başlamadan ~15–30 dk önce haber veririm.\n\n"
                      "🌧 Durum — şu anki 1 saatlik tahmin\n📝 Bildir — yağmuru bana bildir (tahmini iyileştirir)\n"
                      "📍 Konumumu gönder — uyarı konumunu ayarla (varsayılan: Girne)\n"
                      "/sessiz — uyarıları kapat · /ac — aç")
        elif low in ("/durum", "🌧 durum", "durum"):
            self.call("sendMessage", chat_id=self.s["chat_id"], text=self.status_text(self.forecast()),
                      parse_mode="Markdown", reply_markup=MAIN_KB)
        elif low in ("/bildir", "📝 bildir", "bildir"):
            self.ask_report()
        elif low == "/sessiz":
            self.s["alerts"] = False
            self.send("🔕 Uyarılar kapatıldı. Açmak için /ac")
        elif low in ("/ac", "/aç"):
            self.s["alerts"] = True
            self.send("🔔 Uyarılar açık.")
        else:
            self.send("Anlayamadım. 🌧 Durum, 📝 Bildir ya da 📍 Konumumu gönder düğmelerini kullanabilirsin.")

    def handle(self, u: dict):
        m = u.get("message") or u.get("edited_message")
        cq = u.get("callback_query")
        frm = (m or cq or {}).get("from", {})
        if (frm.get("username") or "").lower() != self.user:
            chat = (m or {}).get("chat", {}).get("id") or (cq or {}).get("message", {}).get("chat", {}).get("id")
            if chat and m and (m.get("chat", {}).get("type") == "private"):
                self.call("sendMessage", chat_id=chat, text="Bu bot özel kullanım içindir.")
            return
        chat_id = (m or cq["message"])["chat"]["id"]
        if self.s["chat_id"] != chat_id:
            self.s["chat_id"] = chat_id
            log.info("sohbet bağlandı")
        if cq:
            self.on_callback(cq)
        elif m:
            self.on_message(m)
        save_state(self.s)

    def loop(self):
        self.call("setMyCommands", commands=[
            {"command": "durum", "description": "Şu anki 1 saatlik tahmin"},
            {"command": "bildir", "description": "Yağmuru bildir"},
            {"command": "sessiz", "description": "Uyarıları kapat"},
            {"command": "ac", "description": "Uyarıları aç"}])
        log.info("başladı; sohbet %s", "bağlı" if self.s["chat_id"] else "bekleniyor (/start)")
        while True:
            try:
                ups = self.call("getUpdates", http_timeout=40, offset=self.s["offset"], timeout=25) or []
                for u in ups:
                    self.s["offset"] = u["update_id"] + 1
                    try:
                        self.handle(u)
                    except Exception:
                        log.exception("güncelleme işlenemedi")
                save_state(self.s)
                self.check_alerts()
                self.process_asks()
            except requests.RequestException as e:
                log.warning("ağ: %r", e)
                time.sleep(10)
            except Exception:
                log.exception("döngü hatası")
                time.sleep(10)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if sys.argv[1:2] == ["loop"]:
        Bot().loop()
