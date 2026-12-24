"use client";

import Link from "next/link";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import s from "./history.module.css";

type Site = { id: string; name: string; src: "girne" | "synop" | "aws" | "na"; lat: number; lon: number };
type Result = "hit" | "miss" | "false" | "dry" | "unknown";
type Fc = {
  t0: string; P: number[]; q50: number[]; cover: number; blend: string | null;
  ground_wet: boolean | null; radar_wet: boolean | null; result: Result;
};
type Day = {
  site: Site; date: string; start: string; end: string; lead_min: number[]; rain_p: number;
  forecasts: Fc[]; radar: { t: string; p: number; mm: number }[];
  ground: { src: "synop" | "aws" | "na"; label: string; obs: { t: string; mm?: number; wet?: boolean }[] };
  counts: Record<Result, number>;
};

const TZ = "Europe/Nicosia";
const clock = (ms: number) => new Date(ms).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit", timeZone: TZ });
const longDate = (d: string) =>
  new Date(`${d}T12:00:00Z`).toLocaleDateString("tr-TR", { day: "numeric", month: "long", weekday: "long", timeZone: "UTC" });
const todayLocal = () => new Date().toLocaleDateString("en-CA", { timeZone: TZ });
const shiftDay = (d: string, n: number) => {
  const x = new Date(`${d}T12:00:00Z`);
  x.setUTCDate(x.getUTCDate() + n);
  return x.toISOString().slice(0, 10);
};
const GROUP: Record<Site["src"], string> = {
  girne: "Girne", synop: "Meteoroloji istasyonları", aws: "Resmi otomatik istasyonlar (Güney)", na: "Netatmo ev istasyonları",
};
const VERDICT: Record<Result, string> = {
  hit: "✅ Yağmur bekleniyordu, yağdı.",
  false: "❌ Yağmur bekleniyordu, yağmadı (yanlış alarm).",
  miss: "❌ Yağmur beklenmiyordu ama yağdı (kaçırıldı).",
  dry: "✅ Yağmur beklenmiyordu, yağmadı.",
  unknown: "❔ Bu saat için yer gözlemi yok; yalnızca radarla karşılaştırılabilir.",
};

function readUrl() {
  const q = new URLSearchParams(window.location.search);
  return { site: q.get("nokta"), day: q.get("gun") };
}

export default function History() {
  const [sites, setSites] = useState<Site[] | null>(null);
  const [days, setDays] = useState<string[]>([]);
  const [site, setSite] = useState("girne");
  const [day, setDay] = useState<string>(todayLocal());
  const [data, setData] = useState<Day | null>(null);
  const [loadedKey, setLoadedKey] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [sel, setSel] = useState<number>(-1);

  useEffect(() => {
    fetch("/api/v1/history/sites", { cache: "no-store" })
      .then((r) => r.json())
      .then((j: { sites: Site[]; days: string[]; default: string }) => {
        setSites(j.sites);
        setDays(j.days);
        const u = readUrl();
        if (u.site && j.sites.some((x) => x.id === u.site)) setSite(u.site);
        if (u.day && j.days.includes(u.day)) setDay(u.day);
        else if (j.days.length) setDay(j.days[j.days.length - 1]);
      })
      .catch(() => setErr("Nokta listesi alınamadı."));
  }, []);

  useEffect(() => {
    if (!sites) return;
    const q = new URLSearchParams({ nokta: site, gun: day });
    window.history.replaceState(null, "", `?${q}`);
    let alive = true;
    const key = `${site}|${day}`;
    fetch(`/api/v1/history?site=${encodeURIComponent(site)}&date=${day}`, { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((j: Day) => {
        if (!alive) return;
        setData(j);
        setErr(null);
        setLoadedKey(key);
        const fc = j.forecasts;
        const firstRain = fc.findIndex((f) => f.result === "hit" || f.result === "false" || f.result === "miss");
        setSel(firstRain >= 0 ? firstRain : fc.length - 1);
      })
      .catch(() => { if (alive) { setErr("Bu gün için veri alınamadı."); setData(null); setLoadedKey(key); } });
    return () => { alive = false; };
  }, [site, day, sites]);

  const grouped = useMemo(() => {
    const g: Partial<Record<Site["src"], Site[]>> = {};
    for (const x of sites ?? []) (g[x.src] ??= []).push(x);
    return g;
  }, [sites]);

  if (!sites) return <Shell>{err && <p className={s.muted}>{err}</p>}</Shell>;

  const loading = loadedKey !== `${site}|${day}`;
  const first = days[0], last = days[days.length - 1];
  const fc = data?.forecasts ?? [];
  const nRain = fc.filter((f) => Math.max(...f.P) >= (data?.rain_p ?? 0.5)).length;
  const c = data?.counts;

  return (
    <Shell>
      <p className={s.muted}>
        Motorun her ~9 dakikada bir yaptığı 60 dakikalık tahminler kaydediliyor. Bir nokta ve gün seç; o gün yapılan
        her tahmini ve sonrasında gerçekte ne olduğunu gör.
      </p>

      <div className={s.controls}>
        <select className={s.select} value={site} onChange={(e) => setSite(e.target.value)} aria-label="Nokta">
          {(Object.keys(GROUP) as Site["src"][]).filter((k) => grouped[k]).map((k) => (
            <optgroup key={k} label={GROUP[k]}>
              {grouped[k]!.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
            </optgroup>
          ))}
        </select>
        <div className={s.row}>
          <button className={s.step} onClick={() => setDay(shiftDay(day, -1))} disabled={!first || day <= first} aria-label="Önceki gün">‹</button>
          <input className={s.date} type="date" value={day} min={first} max={last}
                 onChange={(e) => e.target.value && setDay(e.target.value)} aria-label="Gün" />
          <button className={s.step} onClick={() => setDay(shiftDay(day, 1))} disabled={!last || day >= last} aria-label="Sonraki gün">›</button>
        </div>
      </div>

      <div className={loading ? s.dim : undefined}>
        {err && <p className={s.muted}>{err}</p>}
        {data && (
          <>
            <p className={s.lead}>
              {longDate(data.date)}: <b className="tnum">{fc.length}</b> tahmin
              {fc.length > 0 && <>, <b className="tnum">{nRain}</b> tanesinde yağmur bekleniyordu.</>}
              {fc.length === 0 && " — bu gün için kayıt yok."}
            </p>
            {c && fc.length > 0 && (
              <p className={s.muted}>
                Yer gözlemine göre ({data.ground.label}): {c.hit} tuttu · {c.false} yanlış alarm · {c.miss} kaçırıldı ·{" "}
                {c.dry} doğru “yağmaz”{c.unknown > 0 && <> · {c.unknown} tanesinde gözlem yok</>}.
              </p>
            )}
            {fc.length > 0 && <DayChart d={data} sel={sel} onSel={setSel} />}
            {fc.length > 0 && sel >= 0 && sel < fc.length && (
              <Detail d={data} i={sel} onStep={(k) => setSel((x) => Math.min(fc.length - 1, Math.max(0, x + k)))} />
            )}
          </>
        )}
      </div>
    </Shell>
  );
}

function Shell({ children }: { children?: React.ReactNode }) {
  return (
    <div className={s.root}>
      <Link href="/" className={s.back}>← Tahmin</Link>
      <h1 className={s.h1}>Geçmiş tahminler</h1>
      {children}
    </div>
  );
}

/* ---------------------------------------------------------------- gün grafiği */
const W = 1000, ROW = 15, HM_TOP = 50, FS = 36;

function DayChart({ d, sel, onSel }: { d: Day; sel: number; onSel: (i: number) => void }) {
  const ref = useRef<SVGSVGElement>(null);
  const t0 = Date.parse(d.start), t1 = Date.parse(d.end);
  const x = (ms: number) => ((ms - t0) / (t1 - t0)) * W;
  const fc = d.forecasts;
  const xs = useMemo(() => fc.map((f) => x(Date.parse(f.t0))), [fc]); // eslint-disable-line react-hooks/exhaustive-deps
  const colW = Math.max(3, (W * 9.5) / (24 * 60));
  const nL = d.lead_min.length;
  const hmH = nL * ROW;
  const r1 = HM_TOP + hmH + 56, r2 = r1 + 66, axisY = r2 + 16 + 46, H = axisY + 12;

  const pick = useCallback((clientX: number) => {
    const el = ref.current;
    if (!el || xs.length === 0) return;
    const b = el.getBoundingClientRect();
    const vx = ((clientX - b.left) / b.width) * W;
    let best = 0;
    for (let i = 1; i < xs.length; i++) if (Math.abs(xs[i] - vx) < Math.abs(xs[best] - vx)) best = i;
    onSel(best);
  }, [xs, onSel]);

  const strip = (v: boolean | null) => (v === true ? "var(--rain-3)" : v === false ? "var(--line)" : "none");

  return (
    <>
      <h2 className={s.h2}>Gün boyunca</h2>
      <svg ref={ref} className={s.svg} viewBox={`0 0 ${W} ${H}`} role="img"
           aria-label="Gün boyu tahminler: her sütun bir tahmin, yukarıdan aşağı önümüzdeki 60 dakika"
           onPointerDown={(e) => pick(e.clientX)}
           onPointerMove={(e) => e.buttons === 1 && pick(e.clientX)}>
        <text x={0} y={HM_TOP - 12} fontSize={FS} fill="var(--text-3)">Tahmin: şimdi ↓ +60 dk (koyu = olası)</text>
        <rect x={0} y={HM_TOP} width={W} height={hmH} fill="var(--surface)" />
        {fc.map((f, i) =>
          f.P.map((p, k) => p >= 0.05 && (
            <rect key={`${i}-${k}`} x={xs[i] - colW / 2} y={HM_TOP + k * ROW} width={colW} height={ROW}
                  fill="var(--rain-2)" fillOpacity={Math.min(1, p)} />
          )),
        )}
        <text x={0} y={r1 - 12} fontSize={FS} fill="var(--text-3)">Radar: sonraki saatte yağış</text>
        {fc.map((f, i) => f.radar_wet !== null && (
          <rect key={`r${i}`} x={xs[i] - colW / 2} y={r1} width={colW} height={16} fill={strip(f.radar_wet)} />
        ))}
        <text x={0} y={r2 - 12} fontSize={FS} fill="var(--text-3)">Yer gözlemi: sonraki saatte yağış</text>
        {fc.map((f, i) => f.ground_wet !== null && (
          <rect key={`g${i}`} x={xs[i] - colW / 2} y={r2} width={colW} height={16} fill={strip(f.ground_wet)} />
        ))}
        {[0, 3, 6, 9, 12, 15, 18, 21, 24].map((h) => {
          const xx = (h / 24) * W;
          return (
            <g key={h}>
              <line x1={xx} x2={xx} y1={HM_TOP} y2={r2 + 22} stroke="var(--line)" strokeWidth={1} />
              {h % 6 === 0 && (
                <text x={xx} y={axisY} fontSize={FS} fill="var(--text-3)" className="tnum" textAnchor={h === 0 ? "start" : h === 24 ? "end" : "middle"}>
                  {String(h % 24).padStart(2, "0")}:00
                </text>
              )}
            </g>
          );
        })}
        {sel >= 0 && sel < xs.length && (
          <rect x={xs[sel] - colW / 2 - 3} y={HM_TOP - 3} width={colW + 6} height={r2 + 19 - HM_TOP}
                fill="none" stroke="var(--text)" strokeWidth={3} rx={3} />
        )}
      </svg>
      <div className={s.legend}>
        <span><i style={{ background: "var(--rain-3)" }} />yağış</span>
        <span><i style={{ background: "var(--line)" }} />kuru</span>
        <span>boş = veri yok</span>
        <span>Bir tahmine dokun → ayrıntı</span>
      </div>
    </>
  );
}

/* ---------------------------------------------------------------- tek tahmin ayrıntısı */
const DW = 1000, DH = 500, PL = 0, PR = 0, BAR_TOP = 70, BAR_H = 170;

function Detail({ d, i, onStep }: { d: Day; i: number; onStep: (k: number) => void }) {
  const f = d.forecasts[i];
  const t0 = Date.parse(f.t0);
  const lead = d.lead_min;
  const pmax = Math.max(...f.P);
  const kmax = f.P.indexOf(pmax);
  const radarAt = (ms: number) => {
    let best: { p: number; dt: number } | null = null;
    for (const r of d.radar) {
      const dt = Math.abs(Date.parse(r.t) - ms);
      if (dt <= 5 * 60_000 && (!best || dt < best.dt)) best = { p: r.p, dt };
    }
    return best ? best.p : null;
  };
  const gx = (ms: number) => PL + ((ms - t0) / 3_600_000) * (DW - PL - PR);
  const bw = (DW - PL - PR) / lead.length;
  const groundIn = d.ground.obs.filter((o) => {
    const t = Date.parse(o.t);
    return t > t0 && t <= t0 + 3_600_000 + (d.ground.src === "synop" ? 10 * 60_000 : 0);
  });
  const radarY = BAR_TOP + BAR_H + 70, groundY = radarY + 84, axisY = groundY + 70;

  return (
    <div className={s.card}>
      <div className={s.cardHead}>
        <button className={s.step} onClick={() => onStep(-1)} disabled={i === 0} aria-label="Önceki tahmin">‹</button>
        <h3 className="tnum">{clock(t0)} tahmini</h3>
        <button className={s.step} onClick={() => onStep(1)} disabled={i === d.forecasts.length - 1} aria-label="Sonraki tahmin">›</button>
      </div>
      <p className={s.verdict}>{VERDICT[f.result]}</p>
      <p className={s.muted}>
        {pmax >= 0.05
          ? <>En yüksek yağış olasılığı <b className="tnum">%{Math.round(pmax * 100)}</b> ({lead[kmax] === 0 ? "o anda" : `+${lead[kmax]} dk, saat ${clock(t0 + lead[kmax] * 60_000)}`}).</>
          : <>Önümüzdeki saat için yağış olasılığı %5’in altındaydı.</>}
        {f.radar_wet !== null && <> Radar sonraki saatte {f.radar_wet ? "yağış gördü" : "yağış görmedi"}.</>}
        {f.cover < 0.8 && <> Bu noktayı besleyen bölgenin yalnızca %{Math.round(f.cover * 100)}’i radarca gözleniyordu.</>}
      </p>
      <svg className={s.svgSmall} viewBox={`0 0 ${DW} ${DH}`} role="img" aria-label="Seçilen tahminin 60 dakikası ve gerçekleşen">
        <text x={0} y={BAR_TOP - 16} fontSize={FS} fill="var(--text-3)">Tahmin edilen yağış olasılığı</text>
        <line x1={0} x2={DW} y1={BAR_TOP + BAR_H * (1 - d.rain_p)} y2={BAR_TOP + BAR_H * (1 - d.rain_p)}
              stroke="var(--text-3)" strokeDasharray="6 6" strokeWidth={1.5} />
        <text x={0} y={BAR_TOP + BAR_H * (1 - d.rain_p) - 6} fontSize={FS - 6} fill="var(--text-3)">%50</text>
        {f.P.map((p, k) => (
          <rect key={k} x={PL + k * bw + 3} y={BAR_TOP + BAR_H * (1 - Math.max(p, 0.01))} width={bw - 6}
                height={BAR_H * Math.max(p, 0.01)} rx={4} fill="var(--rain-2)" fillOpacity={0.35 + 0.65 * p} />
        ))}
        <line x1={0} x2={DW} y1={BAR_TOP + BAR_H} y2={BAR_TOP + BAR_H} stroke="var(--line)" strokeWidth={2} />

        <text x={0} y={radarY - 12} fontSize={FS} fill="var(--text-3)">Radar o anda</text>
        {lead.map((m, k) => {
          const p = radarAt(t0 + m * 60_000);
          return p === null ? null : (
            <rect key={k} x={PL + k * bw + 3} y={radarY} width={bw - 6} height={20} rx={4}
                  fill={p >= d.rain_p ? "var(--rain-3)" : "var(--line)"} />
          );
        })}

        <text x={0} y={groundY - 12} fontSize={FS} fill="var(--text-3)">
          {d.ground.src === "synop" ? "İstasyon raporu (son 1 saatte yağış)" : "Yağış ölçeri"}
        </text>
        <rect x={0} y={groundY} width={DW} height={20} fill="none" stroke="var(--line)" strokeWidth={1.5} rx={4} />
        {groundIn.map((o) => {
          const t = Date.parse(o.t);
          const wet = d.ground.src === "synop" ? !!o.wet : (o.mm ?? 0) > 0;
          const w = d.ground.src === "synop" ? DW : d.ground.src === "aws" ? (DW * 10) / 60 : (DW * 5) / 60;
          const xr = Math.min(DW, gx(t));
          return (
            <rect key={o.t} x={Math.max(0, xr - w)} y={groundY} width={Math.min(w, xr)} height={20} rx={4}
                  fill={wet ? "var(--rain-3)" : "var(--line)"} />
          );
        })}
        {groundIn.length === 0 && <text x={DW / 2} y={groundY + 16} fontSize={FS - 6} fill="var(--text-3)" textAnchor="middle">ölçüm yok</text>}

        {[0, 15, 30, 45, 60].map((m) => (
          <text key={m} x={gx(t0 + m * 60_000)} y={axisY} fontSize={FS} fill="var(--text-3)" className="tnum" textAnchor={m === 0 ? "start" : m === 60 ? "end" : "middle"}>
            {clock(t0 + m * 60_000)}
          </text>
        ))}
      </svg>
      <div className={s.legend}>
        <span><i style={{ background: "var(--rain-3)" }} />yağış</span>
        <span><i style={{ background: "var(--line)" }} />kuru</span>
        <span>kesikli çizgi: “yağacak” eşiği</span>
      </div>
    </div>
  );
}
