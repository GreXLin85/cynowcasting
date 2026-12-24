"use client";

import { useState } from "react";
import type { Place } from "./types";
import s from "./nowcast.module.css";

// Kullanıcı yağış bildirimi → doğrulama (engine/src/cynowcast/verify/user_reports.py).
// Yalnızca anahtarı olan cihazda görünür: bir kez ?key=... ile açılır, localStorage'da saklanır.
const KEY = "cynowcast.reportKey";

type Kind = "dry" | "rain" | "start" | "stop" | "lighter" | "heavier" | "stopping";
const KINDS: { k: Kind; label: string }[] = [
  { k: "dry", label: "Yağmur yok" },
  { k: "rain", label: "Yağıyor" },
  { k: "start", label: "Başladı" },
  { k: "stop", label: "Durdu" },
  { k: "lighter", label: "Hafifledi" },
  { k: "heavier", label: "Şiddetlendi" },
  { k: "stopping", label: "Diniyor" },
];
const INTENSITY = [
  { v: "drizzle", label: "Çisenti" },
  { v: "light", label: "Hafif" },
  { v: "moderate", label: "Orta" },
  { v: "heavy", label: "Sağanak" },
];
const WHEN: { v: number | null; label: string }[] = [
  { v: 0, label: "Şimdi" },
  { v: 5, label: "~5 dk önce" },
  { v: 10, label: "~10 dk önce" },
  { v: 15, label: "~15 dk önce" },
  { v: 20, label: "~20 dk önce" },
  { v: 30, label: "~30 dk önce" },
  { v: 45, label: "~45 dk önce" },
  { v: 60, label: "~1 sa önce" },
  { v: null, label: "Bilmiyorum" },
];

type Loc = { lat: number; lon: number; label: string };

export default function Report({ place }: { place: Place }) {
  const [key, setKey] = useState<string | null>(() => {
    try {
      const u = new URL(window.location.href);
      const k = u.searchParams.get("key");
      if (k) {
        localStorage.setItem(KEY, k);
        u.searchParams.delete("key");
        window.history.replaceState(null, "", u.pathname + u.search + u.hash);
      }
      return localStorage.getItem(KEY);
    } catch {
      return null;
    }
  });
  const [open, setOpen] = useState(false);
  const [kind, setKind] = useState<Kind | null>(null);
  const [intensity, setIntensity] = useState<string | null>(null);
  const [when, setWhen] = useState<number | null | undefined>(undefined);
  const [loc, setLoc] = useState<Loc | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ text: string; undo?: string } | null>(null);

  const openSheet = () => {
    setOpen(true);
    setMsg(null);
    setLoc({ lat: place.lat, lon: place.lon, label: `seçili yer: ${place.name}` });
    navigator.geolocation?.getCurrentPosition(
      (p) => setLoc({ lat: p.coords.latitude, lon: p.coords.longitude,
        label: `bulunduğun yer (±${Math.round(p.coords.accuracy)} m)` }),
      () => {},
      { enableHighAccuracy: true, timeout: 8000, maximumAge: 300000 },
    );
  };

  if (!key) return null;

  const needsWhen = kind === "start" || kind === "stop";
  const needsIntensity = kind === "rain";
  const ready = kind && (!needsWhen || when !== undefined) && (!needsIntensity || intensity) && loc;

  const reset = () => { setKind(null); setIntensity(null); setWhen(undefined); };

  const send = async () => {
    if (!ready || !loc) return;
    setBusy(true);
    try {
      const r = await fetch("/api/v1/reports", {
        method: "POST",
        headers: { "content-type": "application/json", "x-report-key": key },
        body: JSON.stringify({ lat: loc.lat, lon: loc.lon, kind,
          when_min: needsWhen ? when : 0, intensity: needsIntensity ? intensity : null }),
      });
      if (r.status === 403) {
        localStorage.removeItem(KEY);
        setKey(null);
        return;
      }
      if (!r.ok) throw new Error(String(r.status));
      const d = (await r.json()) as { id: string };
      setOpen(false);
      reset();
      setMsg({ text: "Teşekkürler, bildirimin kaydedildi.", undo: d.id });
      setTimeout(() => setMsg((m) => (m?.undo === d.id ? null : m)), 12000);
    } catch {
      setMsg({ text: "Gönderilemedi, birazdan tekrar dene." });
    } finally {
      setBusy(false);
    }
  };

  const undo = async (id: string) => {
    await fetch(`/api/v1/reports/${id}`, { method: "DELETE", headers: { "x-report-key": key } }).catch(() => {});
    setMsg({ text: "Bildirim geri alındı." });
    setTimeout(() => setMsg(null), 4000);
  };

  return (
    <div className={s.report}>
      {!open && (
        <button className={s.reportBtn} onClick={openSheet}>
          Şu an hava nasıl? Bildir
        </button>
      )}
      {msg && (
        <p className={s.reportMsg} role="status">
          {msg.text}
          {msg.undo && <button className={s.reportUndo} onClick={() => undo(msg.undo!)}>Geri al</button>}
        </p>
      )}
      {open && (
        <div className={s.reportSheet} role="dialog" aria-label="Yağış bildirimi">
          <p className={s.reportQ}>Şu an hava nasıl?</p>
          <div className={s.chips}>
            {KINDS.map((x) => (
              <button key={x.k} className={s.chip} aria-pressed={kind === x.k}
                onClick={() => { setKind(x.k); setIntensity(null); setWhen(undefined); }}>
                {x.label}
              </button>
            ))}
          </div>
          {needsIntensity && (
            <>
              <p className={s.reportQ}>Ne kadar şiddetli?</p>
              <div className={s.chips}>
                {INTENSITY.map((x) => (
                  <button key={x.v} className={s.chip} aria-pressed={intensity === x.v} onClick={() => setIntensity(x.v)}>
                    {x.label}
                  </button>
                ))}
              </div>
            </>
          )}
          {needsWhen && (
            <>
              <p className={s.reportQ}>{kind === "start" ? "Ne zaman başladı?" : "Ne zaman durdu?"}</p>
              <div className={s.chips}>
                {WHEN.map((x) => (
                  <button key={String(x.v)} className={s.chip} aria-pressed={when === x.v} onClick={() => setWhen(x.v)}>
                    {x.label}
                  </button>
                ))}
              </div>
            </>
          )}
          <p className={s.reportLoc}>Konum: {loc?.label ?? "alınıyor…"}</p>
          <div className={s.reportActions}>
            <button className={s.reportSend} disabled={!ready || busy} onClick={send}>
              {busy ? "Gönderiliyor…" : "Gönder"}
            </button>
            <button className={s.reportCancel} onClick={() => { setOpen(false); reset(); }}>Vazgeç</button>
          </div>
        </div>
      )}
    </div>
  );
}
