"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import s from "./accuracy.module.css";

type Outcome = "tuttu" | "tutmadı" | "doğrulanamadı" | "bekleniyor";
type Alert = { t: string; eta: string; max_p: number | null; result: Outcome; timing_err_min: number | null; evidence: string[]; msg: string };
type Score = { pod: number; far: number; csi: number; "hit/miss/false": [number, number, number] };
type LiveGroup = { n: number; n_wet: number; bss: number | null; "p0.2": Score; "p0.5": Score };
type Data = {
  alerts: Alert[];
  alert_counts: Record<Outcome, number>;
  timing: { n: number; median_min: number | null; mae_min: number | null };
  live: { generated: string; days: number; summary: Record<string, LiveGroup> } | null;
  regional_calibration: { global_db: number; regions: Record<string, { n: number; estimate_db: number | null; weight: number; offset_db: number }> } | null;
};

const clock = (iso: string) =>
  new Date(iso).toLocaleString("tr-TR", { timeZone: "Europe/Nicosia", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
const ICON: Record<Outcome, string> = { tuttu: "✅", "tutmadı": "❌", "doğrulanamadı": "❔", bekleniyor: "⏳" };
const LIVE_LABEL: Record<string, string> = { tümü: "Tüm istasyonlar", "kuzey (lat>35.18)": "Kuzey sahili (Girne hattı)" };

export default function Accuracy() {
  const [d, setD] = useState<Data | null>(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    fetch("/api/v1/accuracy", { cache: "no-store" }).then((r) => r.json()).then(setD).catch(() => setErr(true));
  }, []);

  if (err) return <p className={s.muted}>Veri alınamadı.</p>;
  if (!d) return null;
  const c = d.alert_counts;
  const decided = c.tuttu + c["tutmadı"];

  return (
    <div className={s.root}>
      <Link href="/" className={s.back}>← Tahmin</Link>
      <h1 className={s.h1}>Ne kadar isabetli?</h1>
      <p className={s.lead}>
        {decided > 0 ? (
          <>Kesinleşen {decided} yağmur uyarısının <b>{c.tuttu}</b> tanesi tuttu.</>
        ) : (
          <>Henüz sonucu kesinleşmiş uyarı yok.</>
        )}
      </p>
      <p className={s.muted}>
        Kontrol bağımsız yer gözlemleriyle yapılır (kendi radarımızla değil): senin bildirimlerin, Girne meteoroloji istasyonu,
        çevredeki Netatmo yağış ölçerleri. Uyarı konumunun 10 km çevresi, beklenen saatten 30 dk sonrasına kadar.
      </p>

      <div className={s.tiles}>
        <div><b className="tnum">{c.tuttu}</b><span>tuttu</span></div>
        <div><b className="tnum">{c["tutmadı"]}</b><span>tutmadı</span></div>
        <div><b className="tnum">{c["doğrulanamadı"]}</b><span>kanıt yok</span></div>
        <div><b className="tnum">{d.timing.mae_min ?? "—"}</b><span>dk ort. saat hatası</span></div>
      </div>
      {d.timing.n === 0 && (
        <p className={s.muted}>
          Saat hatası için yağmurun ne zaman başladığını bildirmen gerekir (bot tahmini saatten ~10 dk sonra soruyor).
        </p>
      )}

      <h2 className={s.h2}>Son uyarılar</h2>
      {d.alerts.length === 0 && <p className={s.muted}>Henüz uyarı yok.</p>}
      <ul className={s.list}>
        {d.alerts.map((a) => (
          <li key={a.t}>
            <span className={s.icon} aria-label={a.result}>{ICON[a.result]}</span>
            <div>
              <div className="tnum">{clock(a.t)} → beklenen {clock(a.eta).split(" ").pop()}</div>
              <div className={s.muted}>
                {a.result}
                {a.timing_err_min != null && ` · ${a.timing_err_min > 0 ? "+" : ""}${a.timing_err_min} dk`}
                {a.evidence.length > 0 && ` · ${a.evidence.join(", ")}`}
              </div>
            </div>
          </li>
        ))}
      </ul>

      {d.live && (
        <>
          <h2 className={s.h2}>Genel doğrulama (son {d.live.days} gün)</h2>
          <p className={s.muted}>Her ürünün 10–60 dk tahmini, istasyonların saatlik “yağdı/yağmadı” bilgisiyle; olasılık ≥ %50 “yağacak” sayılır.</p>
          <table className={s.table}>
            <thead><tr><th></th><th>Yakalanan</th><th>Yanlış alarm</th><th>Saat</th></tr></thead>
            <tbody>
              {["kuzey (lat>35.18)", "tümü"].filter((k) => d.live!.summary[k]).map((k) => {
                const g = d.live!.summary[k]; const p = g["p0.5"];
                return (
                  <tr key={k}>
                    <td>{LIVE_LABEL[k] ?? k}</td>
                    <td className="tnum">%{Math.round(p.pod * 100)}</td>
                    <td className="tnum">%{Math.round(p.far * 100)}</td>
                    <td className="tnum">{g.n}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </>
      )}

      <p className={s.muted} style={{ marginTop: 16 }}>
        Tek tek tahminlere bakmak için: <Link href="/gecmis">geçmiş tahminler →</Link>
      </p>

      {d.regional_calibration && (
        <p className={s.muted} style={{ marginTop: 24 }}>
          Şiddet ayarı: kuzey için yerel ölçerlerden {d.regional_calibration.regions.north.n} saatlik ıslak eşleşme;
          kuzey şiddeti genel ayara göre {(d.regional_calibration.regions.north.offset_db - d.regional_calibration.global_db).toFixed(1)} dB.
        </p>
      )}
    </div>
  );
}
