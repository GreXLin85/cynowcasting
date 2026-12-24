"use client";

import "maplibre-gl/dist/maplibre-gl.css";
import { Map as MLMap, Marker, setWorkerUrl, type ExpressionSpecification, type ImageSource, type MapMouseEvent } from "maplibre-gl";

// Turbopack worker'ı paketleyemiyor → public/ altından sun (package.json postinstall kopyalar)
setWorkerUrl("/maplibre-gl-worker.mjs");
import { useEffect, useRef, useState } from "react";
import type { Frames } from "./types";
import s from "./nowcast.module.css";

const NOISE = /building|railway|aeroway|shield|oneway|poi|airport|highway_name|highway-name|housenumber/;
const NAME: ExpressionSpecification = ["coalesce", ["get", "name:tr"], ["get", "name:latin"], ["get", "name"]];

function fmtTime(iso: string) {
  return new Date(iso).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Nicosia" });
}

export default function RadarMap({
  frames, lat, lon, onPick,
}: { frames: Frames; lat: number; lon: number; onPick: (lat: number, lon: number) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const map = useRef<MLMap | null>(null);
  const marker = useRef<Marker | null>(null);
  const [idx, setIdx] = useState(() => frames.frames.filter((f) => f.kind === "obs").length - 1);
  const [playing, setPlaying] = useState(false);
  const [ready, setReady] = useState(false);
  const pick = useRef(onPick);
  useEffect(() => {
    pick.current = onPick;
  }, [onPick]);

  useEffect(() => {
    if (!box.current) return;
    const dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const m = new MLMap({
      container: box.current,
      style: `https://tiles.openfreemap.org/styles/${dark ? "dark" : "positron"}`,
      center: [lon, lat],
      zoom: 8.2,
      attributionControl: { compact: true, customAttribution: "Radar: Kıbrıs Meteoroloji Dairesi (DoM)" },
      dragRotate: false,
      pitchWithRotate: false,
    });
    m.touchZoomRotate.disableRotation();
    m.on("style.load", () => {
      const layers = m.getStyle().layers ?? [];
      for (const l of layers) {
        if (NOISE.test(l.id)) m.setLayoutProperty(l.id, "visibility", "none");
        else if (l.type === "symbol" && l.layout && "text-field" in l.layout) m.setLayoutProperty(l.id, "text-field", NAME);
      }
      const firstSymbol = layers.find((l) => l.type === "symbol")?.id;
      const b = frames.bounds;
      m.addSource("radar", {
        type: "image",
        url: frames.frames[Math.max(idx, 0)].url.replace(/^\//, "/api/"),
        coordinates: [b[0], b[1], b[2], b[3]] as [[number, number], [number, number], [number, number], [number, number]],
      });
      m.addLayer({ id: "radar", type: "raster", source: "radar", paint: { "raster-opacity": 0.8, "raster-fade-duration": 0, "raster-resampling": "nearest" } }, firstSymbol);
      // dar haritada kaynak kutusu açık başlıyor → kapat (ⓘ ile açılır)
      box.current?.querySelector(".maplibregl-ctrl-attrib")?.classList.remove("maplibregl-compact-show");
      setReady(true);
    });
    m.on("click", (e: MapMouseEvent) => pick.current(e.lngLat.lat, e.lngLat.lng));
    map.current = m;
    return () => { m.remove(); map.current = null; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [frames.t0]);

  // konum işareti — mavi değil (mavi yağmura ayrılmış)
  useEffect(() => {
    if (!map.current) return;
    if (!marker.current) {
      const el = document.createElement("div");
      el.className = s.pin;
      marker.current = new Marker({ element: el });
    }
    marker.current.setLngLat([lon, lat]).addTo(map.current);
  }, [lat, lon, ready]);

  useEffect(() => {
    const src = map.current?.getSource("radar") as ImageSource | undefined;
    const f = frames.frames[idx];
    if (src && f) src.updateImage({ url: f.url.replace(/^\//, "/api/") });
  }, [idx, frames, ready]);

  useEffect(() => {
    if (!playing) return;
    const t = setInterval(() => setIdx((i) => (i + 1) % frames.frames.length), 700);
    return () => clearInterval(t);
  }, [playing, frames.frames.length]);

  const f = frames.frames[idx];
  return (
    <div className={s.mapWrap}>
      <div ref={box} className={s.map} />
      <div className={s.mapBar}>
        <button className={s.play} onClick={() => setPlaying((p) => !p)} aria-label={playing ? "Durdur" : "Oynat"}>
          {playing ? "❚❚" : "▶"}
        </button>
        <input type="range" min={0} max={frames.frames.length - 1} value={idx} aria-label="Zaman"
          onChange={(e) => { setPlaying(false); setIdx(+e.target.value); }} className={s.range} />
        <span className={`${s.mapTime} tnum`}>
          {f ? (f.kind === "obs" ? fmtTime(f.time) : `+${f.lead_min} dk tahmin`) : ""}
        </span>
      </div>
      <p className={s.mapHint}>Konum seçmek için haritaya dokunun. Taralı alan: radar görmüyor.</p>
    </div>
  );
}
