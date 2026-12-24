"use client";

import Link from "next/link";
import dynamic from "next/dynamic";
import { useCallback, useEffect, useState } from "react";
import RainChart from "./RainChart";
import Report from "./Report";
import { type Forecast, type Frames, PLACES, type Place, nearestName } from "./types";
import s from "./nowcast.module.css";

const RadarMap = dynamic(() => import("./RadarMap"), {
  ssr: false,
  loading: () => <div className={s.mapSkeleton} />,
});

const KEY = "cynowcast.place";
const REFRESH_MS = 60_000;

function ageText(min: number) {
  if (min < 1) return "az önce";
  if (min < 60) return `${Math.round(min)} dk önce`;
  return `${Math.floor(min / 60)} sa önce`;
}

function fmtClock(iso: string) {
  return new Date(iso).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Nicosia" });
}

export default function Nowcast() {
  const [place, setPlace] = useState<Place>(() => {
    try {
      const saved = localStorage.getItem(KEY);
      if (saved) return JSON.parse(saved) as Place;
    } catch {}
    return PLACES[0];
  });
  const [fc, setFc] = useState<Forecast | null>(null);
  const [frames, setFrames] = useState<Frames | null>(null);
  const [err, setErr] = useState(false);
  const [sheet, setSheet] = useState(false);
  const [mapOpen, setMapOpen] = useState(false);
  const [details, setDetails] = useState(false);
  const [locating, setLocating] = useState(false);

  const choose = useCallback((p: Place) => {
    setPlace(p);
    setSheet(false);
    try { localStorage.setItem(KEY, JSON.stringify(p)); } catch {}
  }, []);

  useEffect(() => {
    let alive = true;
    const load = () =>
      fetch(`/api/v1/forecast?lat=${place.lat}&lon=${place.lon}`, { cache: "no-store" })
        .then((r) => {
          if (!r.ok) throw new Error(String(r.status));
          return r.json() as Promise<Forecast>;
        })
        .then((d) => { if (alive) { setFc(d); setErr(false); } })
        .catch(() => { if (alive) setErr(true); });
    load();
    const t = setInterval(load, REFRESH_MS);
    const vis = () => document.visibilityState === "visible" && load();
    document.addEventListener("visibilitychange", vis);
    return () => { alive = false; clearInterval(t); document.removeEventListener("visibilitychange", vis); };
  }, [place.lat, place.lon]);

  useEffect(() => {
    if (!mapOpen || !fc) return;
    if (frames?.t0 === fc.t0) return;
    fetch("/api/v1/frames", { cache: "no-store" }).then((r) => r.json()).then(setFrames).catch(() => {});
  }, [mapOpen, fc, frames?.t0]);

  const locate = () => {
    if (!navigator.geolocation) return;
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (p) => {
        setLocating(false);
        const { latitude: lat, longitude: lon } = p.coords;
        choose({ name: nearestName(lat, lon), lat, lon });
      },
      () => setLocating(false),
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 300000 },
    );
  };

  const stale = fc?.status === "stale";
  const noData = fc?.status === "no_data" || fc?.status === "out_of_area";

  return (
    <div className={s.root}>
      <header className={s.top}>
        <button className={s.place} onClick={() => setSheet((v) => !v)} aria-expanded={sheet}>
          {place.name} <span aria-hidden>▾</span>
        </button>
        {fc && (
          <span className={`${s.age} ${stale ? s.warn : ""} tnum`} title={`Radar gözlemi ${fmtClock(fc.t0)}`}>
            Radar {ageText(fc.data_age_min)}
          </span>
        )}
      </header>

      {sheet && (
        <div className={s.sheet} role="dialog" aria-label="Konum seç">
          <button className={s.sheetItem} onClick={locate} disabled={locating}>
            {locating ? "Konum alınıyor…" : "◎ Konumumu kullan"}
          </button>
          {PLACES.map((p) => (
            <button key={p.name} className={s.sheetItem} onClick={() => choose(p)}
              aria-current={p.name === place.name}>
              {p.name}
            </button>
          ))}
          <button className={s.sheetItem} onClick={() => { setSheet(false); setMapOpen(true); }}>
            Haritadan seç
          </button>
        </div>
      )}

      <section className={s.hero} aria-live="polite">
        {!fc && !err && <div className={s.skelHead} />}
        {err && !fc && (
          <>
            <h1 className={s.headline}>Bağlantı kurulamadı</h1>
            <p className={s.subline}>Birazdan yeniden denenecek.</p>
          </>
        )}
        {fc && (
          <>
            <h1 className={`${s.headline} ${noData ? s.muted : ""}`}>{fc.headline}</h1>
            {fc.subline && <p className={s.subline}>{fc.subline}</p>}
            {fc.lightning?.nearest_km != null && fc.lightning.nearest_km <= 40 && (
              <p className={s.thunder}>⚡ Çevrede şimşek var (en yakın ~{fc.lightning.nearest_km} km, son {fc.lightning.window_min} dk)</p>
            )}
            {stale && <p className={s.badge}>Veri {Math.round(fc.data_age_min)} dk gecikmeli</p>}
          </>
        )}
      </section>

      {fc?.bars && !noData && <RainChart bars={fc.bars} dim={stale} />}
      <Report place={place} />

      <button className={s.link} onClick={() => setMapOpen((v) => !v)} aria-expanded={mapOpen}>
        {mapOpen ? "Haritayı gizle" : "Radar haritası"}
      </button>
      {mapOpen && frames && (
        <RadarMap frames={frames} lat={place.lat} lon={place.lon}
          onPick={(lat, lon) => choose({ name: nearestName(lat, lon), lat, lon })} />
      )}

      <button className={s.link} onClick={() => setDetails((v) => !v)} aria-expanded={details}>
        Ayrıntılar
      </button>
      {details && fc && (
        <dl className={s.details}>
          <div><dt>Güven</dt><dd>{fc.confidence ?? "—"}</dd></div>
          <div><dt>Son radar gözlemi</dt><dd className="tnum">{fmtClock(fc.t0)}</dd></div>
          {fc.radar_view && (
            <div>
              <dt>Bu noktayı gören radar</dt>
              <dd className="tnum">
                {fc.radar_view.radar === "LCA" ? "Larnaka" : "Baf"} · {fc.radar_view.distance_km} km ·
                ışın ~{(fc.radar_view.beam_height_m / 1000).toFixed(1)} km yükseklikte
              </dd>
            </div>
          )}
          <div><dt>Yöntem</dt><dd>{fc.method.toUpperCase()} · {fc.n_ens} senaryo</dd></div>
          <div><dt>İsabet</dt><dd><Link className={s.inlineLink} href="/isabet">Tahminler ne kadar tuttu? →</Link></dd></div>
          <div><dt>Geçmiş</dt><dd><Link className={s.inlineLink} href="/gecmis">Geçmiş tahminleri incele →</Link></dd></div>
          <div className={s.note}>
            Çubuk yüksekliği yağış şiddetini, koyuluğu olasılığı gösterir. Tahmin deneyseldir;
            resmi meteorolojik uyarıların yerini tutmaz. Kaynak: Kıbrıs Meteoroloji Dairesi radarları.
          </div>
        </dl>
      )}
    </div>
  );
}
