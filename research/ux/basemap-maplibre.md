---
title: "MapLibre GL JS + free basemaps: OpenFreeMap (positron/dark) and Protomaps (grayscale/white/black)"
link:
  - "https://openfreemap.org/"
  - "https://openfreemap.org/quick_start/"
  - "https://tiles.openfreemap.org/styles/positron"
  - "https://docs.protomaps.com/basemaps/flavors"
  - "https://docs.protomaps.com/basemaps/maplibre"
  - "https://github.com/maplibre/maplibre-gl-js"
  - "https://maplibre.org/maplibre-gl-js/docs/examples/animate-a-series-of-images/"
  - "https://www.openstreetmap.org/copyright"
year: 2026
kind: ux
tags: [maplibre, basemap, openfreemap, protomaps, attribution, osm]
relevance: 3
status: read
---

# Basemap: MapLibre + OpenFreeMap / Protomaps

## TL;DR
- **OpenFreeMap**: free, no key, no request/view limits, commercial use allowed; styles `positron` (light gray, ideal for data visualization), `dark`, `liberty`, `bright`, `fiord`. MapLibre adds the attribution automatically.
- **Protomaps**: a single **PMTiles** file (hosted on our own server / CDN), with the `grayscale`, `white`, `black` "data-viz" flavors from `@protomaps/basemaps` + `light`/`dark`. A small extract for Cyprus can be self-hosted → zero external dependencies.
- In both cases the OSM attribution is **mandatory** ("© OpenStreetMap"); the compact attribution control keeps it minimal, but it cannot be hidden.

## What it means for cynowcast
- v1: **OpenFreeMap positron** (light) + **dark** (dark) — zero infrastructure. Verified (2026-12-12): both style URLs returned 200; the positron background is `rgb(242,243,240)`, dark is `rgb(12,12,12)`.
- v2 / prod: a Protomaps PMTiles extract for the Cyprus bbox (`pmtiles extract`), `grayscale`/`black` flavor, served from our own domain → no SLA dependency (OpenFreeMap has "no SLA").
- The map is **secondary** on the main screen: a small, non-interactive (static) preview → full screen on tap. For a minimal style, POI, road shield and building layers are hidden; only the coastline, water, main roads and place names remain (Turkish `name:tr` → fallback `name`).
- Radar layer: an `image` source (forecast frames as PNG, 4 corner coordinates) + a `raster` layer, `raster-fade-duration: 0`, frames swapped with `updateImage({url})` (the official MapLibre example "animate a series of images").

## Details

### OpenFreeMap
- Style URLs: `https://tiles.openfreemap.org/styles/{positron|liberty|bright|dark|fiord}`.
- Sources: `openmaptiles` vector (`https://tiles.openfreemap.org/planet`, maxzoom 14) + `ne2_shaded` raster (z≤6). Glyphs: `https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf`.
- TileJSON attribution (automatic): `OpenFreeMap © OpenMapTiles Data from OpenStreetMap`. For other clients, print or video use, these three must be written out with links; the "OpenFreeMap" part is optional but requested.
- No registration, API key or cookies; MIT license; runs on donations; **no SLA**.
- Positron layers (55): `background, park, water, landuse_residential, building, highway_*, railway_*, boundary_*, label_*` … To hide for minimalism: `building`, `highway-shield-*`, `road_shield_us`, `railway*`, `aeroway*`, `highway-name-*`, `label_other`, `airport`.
- **Watch out:** the `dark` style uses different layer ids (`place_village`, `place_city`, `highway_name_other`, `water_name` …) → filter by regex/type instead of hard-coding ids. The dark style's label expression joins `name:latin` + `\n` + `name:nonlatin` → in Cyprus this gives "Kyrenia / Κερύνεια" on two lines; a `text-field` override is required.

```ts
import maplibregl from 'maplibre-gl';
const map = new maplibregl.Map({
  container: 'map',
  style: dark ? 'https://tiles.openfreemap.org/styles/dark'
              : 'https://tiles.openfreemap.org/styles/positron',
  center: [33.3167, 35.3364],   // Girne
  zoom: 9,
  attributionControl: { compact: true },
  interactive: false,           // preview on the main screen
});
map.on('style.load', () => {
  const layers = map.getStyle().layers;
  // Hide noisy layers (ids vary by style: positron 'label_*', dark 'place_*')
  for (const l of layers)
    if (/building|railway|aeroway|shield|oneway|poi|airport|highway_name|highway-name/.test(l.id))
      map.setLayoutProperty(l.id, 'visibility', 'none');
  // Turkish labels; the default expression stacks Latin + Greek on two lines → one name
  const nameExpr = ['coalesce', ['get','name:tr'], ['get','name:latin'], ['get','name']];
  for (const l of layers)
    if (l.type === 'symbol' && l.layout?.['text-field'])
      map.setLayoutProperty(l.id, 'text-field', nameExpr);
  const firstSymbol = layers.find(l => l.type === 'symbol')?.id;
  map.addSource('radar', { type: 'image', url: frameUrl(0),
    coordinates: [[w,n],[e,n],[e,s],[w,s]] });
  map.addLayer({ id: 'radar', type: 'raster', source: 'radar',
    paint: { 'raster-opacity': 0.75, 'raster-fade-duration': 0 } }, firstSymbol); // below the labels
});
```

### Protomaps
- Flavors: `light`, `dark` (general purpose, with icons), `white`, `grayscale`, `black` (**for data visualization**).
- Usage: `layers("protomaps", namedFlavor("grayscale"), {lang: "tr"})`; source `url: "pmtiles://https://<host>/cyprus.pmtiles"`; glyphs `https://protomaps.github.io/basemaps-assets/fonts/{fontstack}/{range}.pbf`; sprite `.../sprites/v4/<flavor>`. Register the `pmtiles` protocol with `maplibregl.addProtocol('pmtiles', new Protocol().tile)`.
- Attribution: `<a href="https://protomaps.com">Protomaps</a> © <a href="https://openstreetmap.org">OpenStreetMap</a>`. License: code BSD, data ODbL.

### Attribution & minimalism
- ODbL requires "© OpenStreetMap contributors" to be visible. `attributionControl: {compact: true}` → a small "ⓘ" button; even if the map is a small preview, the attribution must stay in that box (automatic with live MapLibre instead of a static PNG).
- The radar data source should also be added to the attribution: `customAttribution: 'Radar: KKTC/Kıbrıs Meteoroloji Dairesi'` ("Radar: Northern Cyprus/Cyprus Meteorological Department"; exact wording depends on the data license).

### Minimal map style checklist
- The basemap is **gray** (saturation ~0), precipitation in single-hue shades → figure/ground separation.
- User location: an 8 px filled circle, 2 px white border, primary text color (not blue — blue is reserved for rain).
- Zoom 8–10 (Girne (Kyrenia) + approaching rain ~30–60 km away). No compass/zoom buttons on the main screen.
- `prefers-reduced-motion`: the radar loop should not autoplay; a single "now" frame + a play button.

## Open questions
- How complete is `name:tr` for Cyprus place names in OpenFreeMap? (Girne/Kyrenia/Κερύνεια) — the two-language issue is politically sensitive; test the `name:tr` → `name:en` → `name` order.
- Our MapLibre version seems to lack a `raster-color` (data→color mapping) paint property (a note from the Context7 source code) → radar coloring should be done on the server as PNG.
- Measure the size of a Protomaps Cyprus extract (z0–14); probably a few tens of MB.
