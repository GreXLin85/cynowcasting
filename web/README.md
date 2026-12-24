# web: the interface

The Next.js interface of cynowcast. On one screen it shows one sentence, a 60-minute bar chart and a collapsible radar map.
Design rationale: [ADR-006](../docs/decisions/ADR-006-interface.md).

## Pages

| Address | Contents |
|---|---|
| `/` | Forecast sentence for the location, bar chart, radar map |
| `/isabet` | How accurate the forecasts and Telegram alerts were |
| `/gecmis` | All forecasts for a point on one day |

## Running

The API (`engine/`) must be running on port 8000; `/api/*` requests are forwarded there (`next.config.ts`).

```bash
pnpm install
```
```bash
pnpm dev
```

For production: `pnpm build && pnpm start --port 3000`. Code checks: `pnpm lint`.

## Components (`components/`)

- `Nowcast.tsx`: home page; `RainChart.tsx` chart, `RadarMap.tsx` MapLibre map, `Report.tsx` rain report.
- `Accuracy.tsx`: accuracy page.
- `History.tsx`: history page.
