export type Bar = { start_min: number; p: number; mm_h: number };
export type SeriesPoint = { min: number; p: number; p10: number; p50: number; p90: number; observed: number };
export type RainEvent = { kind: "start" | "stop"; earliest: number | null; likely: number | null; latest: number | null };

export type Forecast = {
  status: "ok" | "stale" | "no_data" | "out_of_area";
  headline: string;
  subline: string;
  t0: string;
  data_age_min: number;
  raining_now?: boolean | null;
  events?: RainEvent[];
  peak_class?: string | null;
  peak_mm_h?: number | null;
  max_p?: number;
  confidence?: "yüksek" | "orta" | "düşük";
  bars?: Bar[];
  series?: SeriesPoint[];
  method: string;
  n_ens: number;
  radar_view: { radar: string; elevation_deg: number; beam_height_m: number; distance_km: number; blockage: number } | null;
  location: { lat: number; lon: number };
  lightning?: { flashes: number; nearest_km: number | null; window_min: number; latest_slot: string } | null;
};

export type Frames = {
  t0: string;
  bounds: [number, number][];
  frames: { file: string; time: string; kind: "obs" | "forecast"; lead_min?: number; url: string }[];
};

export type Place = { name: string; lat: number; lon: number };

export const PLACES: Place[] = [
  { name: "Girne", lat: 35.3364, lon: 33.3182 },
  { name: "Lefkoşa", lat: 35.1856, lon: 33.3823 },
  { name: "Gazimağusa", lat: 35.1149, lon: 33.9192 },
  { name: "Güzelyurt", lat: 35.1983, lon: 32.9939 },
  { name: "Lefke", lat: 35.1167, lon: 32.85 },
  { name: "İskele", lat: 35.2866, lon: 33.8922 },
  { name: "Larnaka", lat: 34.9182, lon: 33.6201 },
  { name: "Limasol", lat: 34.6786, lon: 33.0413 },
  { name: "Baf", lat: 34.7754, lon: 32.4245 },
];

export function nearestName(lat: number, lon: number): string {
  let best = { d: Infinity, n: "Seçilen konum" };
  for (const p of PLACES) {
    const d = Math.hypot((p.lat - lat) * 111, (p.lon - lon) * 91);
    if (d < best.d) best = { d, n: p.name };
  }
  return best.d < 6 ? best.n : "Seçilen konum";
}
