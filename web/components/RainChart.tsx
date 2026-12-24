import type { Bar } from "./types";
import s from "./nowcast.module.css";

// Bantlar mm/h (research/ux/next-hour-precip-patterns.md): yükseklik log ölçekli
const BANDS = [
  { v: 0.5, label: "hafif" },
  { v: 2.5, label: "orta" },
  { v: 7.6, label: "kuvvetli" },
];
const H = 120; // çizim yüksekliği (px, viewBox)
const W = 300;
const MAXV = 16;

function y(v: number) {
  if (v <= 0.05) return 0;
  const t = Math.log10(1 + v * 4) / Math.log10(1 + MAXV * 4);
  return Math.min(1, t) * H;
}

function color(v: number) {
  if (v >= 7.6) return "var(--rain-4)";
  if (v >= 2.5) return "var(--rain-3)";
  if (v >= 0.5) return "var(--rain-2)";
  return "var(--rain-1)";
}

export default function RainChart({ bars, dim }: { bars: Bar[]; dim?: boolean }) {
  const bw = W / bars.length;
  const dry = bars.every((b) => b.p < 0.15 || b.mm_h < 0.1);
  return (
    <figure className={s.chart} style={{ opacity: dim ? 0.45 : 1 }}>
      <svg viewBox={`0 0 ${W + 44} ${H + 22}`} role="img"
        aria-label={dry ? "Önümüzdeki 60 dakika yağış beklenmiyor" : "Önümüzdeki 60 dakikanın yağış yoğunluğu, 5 dakikalık dilimler"}>
        {BANDS.map((b) => (
          <g key={b.label}>
            <line x1={0} x2={W} y1={H - y(b.v)} y2={H - y(b.v)} stroke="var(--line)" strokeWidth={1} />
            <text x={W + 6} y={H - y(b.v) + 4} className={s.axis}>{b.label}</text>
          </g>
        ))}
        <line x1={0} x2={W} y1={H + 0.5} y2={H + 0.5} stroke="var(--text-3)" strokeWidth={1} opacity={0.5} />
        {bars.map((b, i) => {
          const v = b.p < 0.15 ? 0 : b.mm_h;
          const h = Math.max(y(v), v > 0 ? 3 : 0);
          return (
            <rect key={i} x={i * bw + 2} y={H - h} width={bw - 4} height={h} rx={3}
              fill={color(v)} opacity={0.35 + 0.65 * Math.min(1, b.p)}>
              <title>{`${b.start_min}–${b.start_min + 5} dk: olasılık %${Math.round(b.p * 100)}`}</title>
            </rect>
          );
        })}
        {[0, 15, 30, 45, 60].map((m) => (
          <text key={m} x={(m / 60) * W} y={H + 17} className={`${s.axis} tnum`}
            textAnchor={m === 0 ? "start" : m === 60 ? "end" : "middle"}>
            {m === 0 ? "Şimdi" : m === 60 ? "60 dk" : m}
          </text>
        ))}
      </svg>
    </figure>
  );
}
