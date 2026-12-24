"""Nokta zaman serisi ve olay çıkarımı.

Girdi: öncü alanları (ensemble veya deterministik), taşınmış gözlem maskesi,
t0'daki gözlem. Çıktı: 0..60 dk dakikalık seri + olay özeti + güven.

İlkeler (bkz. research/synthesis.md, ADR-004):
- Komşuluk yarıçapı öncüyle büyür: r(τ) = R0 + RK·τ (km) — konum belirsizliği.
- P(yağış) = (üye × komşuluk pikseli) içinde R ≥ thr oranı.
- Başlangıç/bitiş tek dakika değil ARALIK: P eşikleri (lo, mid, hi) geçişleri.
- Gözlenmemiş kaynak → "veri yok", asla "yağış yok".
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np

RAIN_THR = 0.1         # mm/h — yağış var/yok
R0_KM, RK_KM = 2.0, 0.1  # komşuluk: 2 km + 0.1 km/dk (EXP-008: R0/RK farkları küçük)
# EXP-007: ham STEPS komşuluk olasılığı iyi kalibre → yüzdeler dürüst.
# EXP-008: başlangıç tespitinde en iyi CSI P ≥ 0.2 → "olabilir" kademesi; "başlıyor" için P ≥ 0.5.
P_LO, P_MID, P_HI = 0.2, 0.5, 0.7
# Veri yaşı = şimdi − hacim başlangıcı. Agromet ~7 dk gecikmeli yayımlar, döngü 9.3 dk
# → normal yaş 7–17 dk. Bayat: > 25 dk (bir tarama kaçtı); veri yok: > 40 dk.
AGE_STALE, AGE_NODATA = 25.0, 40.0
MAX_SHIFT = 20.0  # öncüler 60 + MAX_SHIFT dk'ya kadar üretilir
CLASSES = [(0.1, "çisenti"), (0.5, "hafif"), (2.5, "orta"), (7.6, "kuvvetli")]


def intensity_class(r: float) -> str | None:
    name = None
    for thr, n in CLASSES:
        if r >= thr:
            name = n
    return name


def _disk(radius_px: float) -> np.ndarray:
    r = int(np.ceil(radius_px))
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= radius_px * radius_px + 1e-9


def sample_point(fields: np.ndarray, i: int, j: int, radius_px: float) -> np.ndarray:
    """fields (..., ny, nx) → disk içindeki değerler (..., n_px)."""
    d = _disk(radius_px)
    r = d.shape[0] // 2
    ny, nx = fields.shape[-2:]
    i0, i1, j0, j1 = max(i - r, 0), min(i + r + 1, ny), max(j - r, 0), min(j + r + 1, nx)
    sub = fields[..., i0:i1, j0:j1]
    dd = d[(i0 - (i - r)):(i0 - (i - r)) + (i1 - i0), (j0 - (j - r)):(j0 - (j - r)) + (j1 - j0)]
    return sub[..., dd]


@dataclass
class PointSeries:
    minutes: np.ndarray        # (61,) 0..60
    p_rain: np.ndarray         # P(R ≥ thr)
    r_p10: np.ndarray
    r_p50: np.ndarray
    r_p90: np.ndarray
    observed: np.ndarray       # kaynak bölgenin gözlenmiş oranı (0..1)


def point_series(ens: np.ndarray, obs: np.ndarray, lead_min: np.ndarray, now_rain: np.ndarray,
                 now_obs: np.ndarray, i: int, j: int, km_per_px: float = 1.0,
                 shift_min: float = 0.0, thr: float = RAIN_THR, rn: np.ndarray | None = None) -> PointSeries:
    """ens (M, L, ny, nx) mm/h (deterministik için M=1); obs (L, ny, nx) 0/1;
    lead_min (L,) dakika (t0'dan); now_rain/now_obs (ny, nx) t0 gözlemi.
    shift_min: veri yaşı — seri ŞİMDİ'den başlar (dk m → öncü m + shift).
    thr: P eşiği (MFB ofsetiyle ölçeklenmiş 0.1 mm/h; ürün meta p_thr_mm_h).
    rn: (L, ny, nx) RainNet ham birim alanları → P karması (ADR-007); None ise saf STEPS."""
    if rn is not None:
        from cynowcast.nowcast.blend import prob as blend_prob
    M, L = ens.shape[:2]
    leads = np.concatenate([[0.0], lead_min])
    P = np.zeros(L + 1); q10 = np.zeros(L + 1); q50 = np.zeros(L + 1); q90 = np.zeros(L + 1); ob = np.zeros(L + 1)
    for k in range(L + 1):
        rad = (R0_KM + RK_KM * leads[k]) / km_per_px
        if k == 0:
            v = sample_point(np.nan_to_num(now_rain)[None], i, j, R0_KM / km_per_px).ravel()
            o = sample_point(now_obs[None].astype(np.float32), i, j, R0_KM / km_per_px).ravel()
        else:
            v = sample_point(ens[:, k - 1], i, j, rad).ravel()
            o = sample_point(obs[k - 1][None], i, j, rad).ravel()
        P[k] = float((v >= thr).mean()) if v.size else 0.0
        if k > 0 and rn is not None and v.size:
            P[k] = blend_prob(P[k], sample_point(rn[k - 1][None], i, j, rad).ravel(), float(leads[k]))
        q10[k], q50[k], q90[k] = (np.percentile(v, [10, 50, 90]) if v.size else (0, 0, 0))
        ob[k] = float(o.mean()) if o.size else 0.0
    mins = np.arange(61, dtype=float)
    f = lambda a: np.interp(mins + shift_min, leads, a)
    return PointSeries(mins, f(P), f(q10), f(q50), f(q90), f(ob))


@dataclass
class Event:
    kind: str                    # "start" | "stop"
    earliest: int | None         # dk (P_HI geçişi — erken uç)
    likely: int | None           # dk (P_MID)
    latest: int | None           # dk (P_LO — geç uç)


@dataclass
class Summary:
    status: str                  # ok | stale | no_data
    raining_now: bool | None
    events: list[Event] = field(default_factory=list)
    peak_class: str | None = None
    peak_mm_h: float | None = None
    max_p: float = 0.0
    confidence: str = "düşük"    # yüksek | orta | düşük
    headline: str = ""
    subline: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


def _cross(p: np.ndarray, thr: float, up: bool, start: int) -> int | None:
    for t in range(start, len(p)):
        if (p[t] >= thr) if up else (p[t] < thr):
            return t
    return None


def _round5(x: int) -> int:
    return int(5 * round(x / 5.0))


def extract_events(s: PointSeries, data_age_min: float) -> Summary:
    if data_age_min > AGE_NODATA or s.observed[:16].mean() < 0.5:
        return Summary("no_data", None, headline="Tahmin sunulamıyor",
                       subline="Radar verisi yok veya bu bölge görülemiyor. Bu, yağmur olmadığı anlamına gelmez.")
    status = "stale" if data_age_min > AGE_STALE else "ok"
    p = s.p_rain
    raining = bool(p[0] >= P_MID)
    events: list[Event] = []
    t = 0
    state = raining
    while t < 60 and len(events) < 4:
        if not state:
            mid = _cross(p, P_MID, True, t + 1)
            if mid is None:
                break
            lo_t = _cross(p, P_LO, True, t + 1)
            hi_t = _cross(p, P_HI, True, t + 1)
            events.append(Event("start", lo_t, mid, hi_t))
            t, state = mid, True
        else:
            mid = _cross(p, P_MID, False, t + 1)
            if mid is None:
                break
            hi_t = _cross(p, P_HI, False, t + 1)   # P 0.7 altına iniş = erken bitiş
            lo_t = _cross(p, P_LO, False, t + 1)   # P 0.3 altına iniş = geç bitiş
            events.append(Event("stop", hi_t, mid, lo_t))
            t, state = mid, False
    wet = p >= P_MID
    peak = float(s.r_p50[wet].max()) if wet.any() else float(s.r_p90.max())
    pc = intensity_class(peak) if wet.any() else None
    # Güven: gözlem kapsaması × olasılığın keskinliği
    sharp = float(np.mean(np.abs(p - 0.5) * 2))
    cover = float(s.observed.mean())
    score = sharp * cover * (0.7 if status == "stale" else 1.0)
    conf = "yüksek" if score > 0.75 else "orta" if score > 0.45 else "düşük"
    sm = Summary(status, raining, events, pc, round(peak, 2), round(float(p.max()), 2), conf)
    sm.headline, sm.subline = wording(sm, s)
    return sm


def _rng(a: int | None, b: int | None, likely: int | None) -> str:
    vals = [v for v in (a, b) if v is not None]
    if likely is not None:
        vals.append(likely)
    lo, hi = _round5(min(vals)), _round5(max(vals))
    if hi - lo < 10:  # en az 10 dk genişlik — dürüst belirsizlik
        c = _round5(likely if likely is not None else (lo + hi) / 2)
        lo, hi = max(c - 5, 0), c + 5
    return f"{lo}–{hi} dk"


def wording(sm: Summary, s: PointSeries) -> tuple[str, str]:
    """Türkçe başlık ve alt satır (research/ux/microcopy-tr.md)."""
    cls = sm.peak_class or "hafif"
    starts = [e for e in sm.events if e.kind == "start"]
    stops = [e for e in sm.events if e.kind == "stop"]
    if not sm.raining_now and not starts:
        if sm.max_p >= P_LO:
            t_lo = _cross(s.p_rain, P_LO, True, 0)
            t_pk = int(np.argmax(s.p_rain))
            when = f" · {_rng(t_lo, t_pk, None)} içinde" if t_lo is not None else ""
            return "Yağmur olabilir", f"Olasılık en çok %{int(round(sm.max_p * 100, -1))}{when}"
        return "Önümüzdeki 1 saat yağmur yok", ""
    if sm.raining_now:
        if not stops:
            return f"{cls.capitalize()} yağmur sürüyor", "En az 1 saat devam edebilir"
        st = stops[0]
        sub = f"{cls.capitalize()} yağmur"
        if starts:
            sub += f" · {_rng(starts[0].earliest, starts[0].latest, starts[0].likely)} sonra yeniden başlayabilir"
        return f"Yağmur {_rng(st.earliest, st.latest, st.likely)} içinde diniyor", sub
    st = starts[0]
    head = f"Yağmur {_rng(st.earliest, st.latest, st.likely)} içinde başlıyor"
    if cls == "çisenti":
        head = f"Çisenti {_rng(st.earliest, st.latest, st.likely)} içinde başlayabilir"
    end = next((e for e in stops if e.likely is not None and e.likely > (st.likely or 0)), None)
    if end is not None and st.likely is not None:
        dur = max(end.likely - st.likely, 5)
        sub = f"{cls.capitalize()} · yaklaşık {_round5(dur) or 5} dk sürer"
        if len(starts) > 1:
            sub += " · aralıklı"
    else:
        sub = f"{cls.capitalize()} · en az 1 saat sürebilir"
    return head, sub
