"""Canlı doğrulama raporu: günlüğe yazılan nokta tahminleri (verify/fc) ↔ yer gözlemi.

Olay: "t0'dan sonraki 60 dk'da noktada yağış". Tahmin olasılığı p = max_{0..60 dk} P.
  SYNOP  : T ∈ [t0+55, t0+70] dk olan saatlik rapor (ww: son ~1 saatte yağış)
  Netatmo: (t0, t0+60] içinde rain_live > 0 olan ölçüm (en az 6 ölçüm şartı; istasyon susmuşsa sayılmaz)
  AWS    : (t0, t0+60] içindeki 10 dk pencerelerinde station_rain > 0 (en az 4 pencere)
  Kullanıcı bildirimleri (verify/user_reports.py): şimdiki durum, 10–60 dk önceki tahmin, başlama/durma zamanı hatası
Kullanım: uv run python -m cynowcast.verify.report [gün_sayısı]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np

from cynowcast.config import DATA_DIR
from cynowcast.verify.ground import VDIR, load_synop


def _fc(days: int) -> list[dict]:
    rows = []
    for p in sorted((VDIR / "fc").glob("*.jsonl"))[-days:]:
        rows += [json.loads(l) for l in p.read_text().splitlines()]
    return rows


def _netatmo() -> dict:
    by = defaultdict(list)
    for p in sorted((DATA_DIR / "netatmo").glob("*.jsonl")):
        for l in p.read_text().splitlines():
            r = json.loads(l)
            by[r["sid"]].append((r["t"], r["live"] or 0))
    return {k: np.array(sorted(v)) for k, v in by.items()}


def _aws() -> dict:
    by = defaultdict(list)
    p = DATA_DIR / "aws" / "obs.jsonl"
    if p.exists():
        for l in p.read_text().splitlines():
            w = json.loads(l)
            t = datetime.fromisoformat(w["end_utc"]).timestamp()
            for o in w["obs"]:
                if o.get("station_rain") is not None and o["station_rain"] >= 0:
                    by[o["station_name"]].append((t, o["station_rain"]))
    return {k: np.array(sorted(v)) for k, v in by.items()}


def truth(src: str, key: str, t0: datetime, syn: dict, na: dict, aws: dict) -> bool | None:
    """t0'dan sonraki 60 dk'da istasyonda yağış oldu mu (yer gözlemi); kanıt yetersizse None."""
    a, b = t0.timestamp(), t0.timestamp() + 3600
    if src == "synop":
        for m in range(55, 71):
            T = (t0 + timedelta(minutes=m)).replace(second=0, microsecond=0)
            if T.minute == 0 and (key, T.isoformat()) in syn:
                return syn[(key, T.isoformat())]
    elif src == "na" and key in na:
        s = na[key]; w = s[(s[:, 0] > a) & (s[:, 0] <= b)]
        if len(w) >= 6:
            return bool((w[:, 1] > 0).any())
    elif src == "aws" and key in aws:
        s = aws[key]; w = s[(s[:, 0] > a) & (s[:, 0] <= b)]
        if len(w) >= 4:
            return bool((w[:, 1] > 0).any())
    return None


def synop_wet() -> dict:
    return {(r["sid"], r["t"]): r["wet"] for r in load_synop() if r["wet"] is not None}


def match(days: int = 7) -> list[dict]:
    fc = _fc(days)
    syn = synop_wet()
    na, aws = _netatmo(), _aws()
    out = []
    for r in fc:
        t0 = datetime.fromisoformat(r["t0"])
        p = max(r["P"])
        src, key = r["site"].split(":", 1) if ":" in r["site"] else ("girne", "")
        y = truth(src, key, t0, syn, na, aws)
        if y is not None:
            out.append({"src": src, "site": r["site"], "t0": r["t0"], "p": p, "y": int(y), "lat": r["lat"]})
    return out


def summarize(rows: list[dict]) -> dict:
    res = {}
    for name, sel in [("tümü", rows)] + [(s, [x for x in rows if x["src"] == s]) for s in ("synop", "na", "aws")] + \
                     [("kuzey (lat>35.18)", [x for x in rows if x["lat"] > 35.18])]:
        if not sel:
            continue
        y = np.array([x["y"] for x in sel]); p = np.array([x["p"] for x in sel])
        d = {"n": len(y), "n_wet": int(y.sum())}
        clim = ((y.mean() - y) ** 2).mean()
        d["bss"] = round(float(1 - ((p - y) ** 2).mean() / clim), 3) if clim > 0 else None
        for thr in (0.2, 0.5):
            f = p >= thr
            h, m, fa = int((f & (y == 1)).sum()), int((~f & (y == 1)).sum()), int((f & (y == 0)).sum())
            d[f"p{thr}"] = {"pod": round(h / max(h + m, 1), 3), "far": round(fa / max(h + fa, 1), 3),
                            "csi": round(h / max(h + m + fa, 1), 3), "hit/miss/false": [h, m, fa]}
        res[name] = d
    return res


def write_report(days: int = 7) -> dict:
    """report.json'u yenile (verify döngüsü 30 dk'da bir; /v1/accuracy okur)."""
    from cynowcast.verify.user_reports import evaluate as user_eval
    d = {"generated": datetime.now(timezone.utc).isoformat(), "days": days, "summary": summarize(match(days)),
         "user_reports": user_eval()}
    tmp = VDIR / "report.json.tmp"
    tmp.write_text(json.dumps(d, indent=1, ensure_ascii=False))
    tmp.replace(VDIR / "report.json")
    return d


if __name__ == "__main__":
    d = write_report(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
    print(json.dumps({k: d[k] for k in ("summary", "user_reports")}, indent=1, ensure_ascii=False))
