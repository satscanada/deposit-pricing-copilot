# Deposit Pricing Copilot — product UI

React + Vite + TypeScript + Tailwind CSS v4 + [shadcn/ui](https://ui.shadcn.com).

## Dev

```bash
cd frontend
npm install
npm run dev
```

With the FastAPI app on port **8000**, `vite.config.ts` proxies `/api` to `http://127.0.0.1:8000` so the browser can call `POST /api/v1/pricing/recommend` without CORS setup during local development.

## Docker (full stack)

From the **repository root**:

```bash
./scripts/docker_up.sh
```

Opens **http://localhost:8080** — nginx serves the static build and proxies `/api` to the `api` container. Ensure Postgres is migrated and seeded (the script does this before `docker compose --profile demo up`).

## Components

- **`PricingInput`** — request form; `onSubmit` may be async (used with loading state).
- **`PricingOutput`** — final rate, tier badge, score table, reason codes, caps, explanation, NBA.
- **`TracePanel`** — scrollable pipeline steps (`trace[]`), expandable raw JSON per step.

## API client

- **`src/api/recommend.ts`** — `postPricingRecommend()` → `POST /api/v1/pricing/recommend` (relative URL, Vite proxy in dev).
- Types: `src/types/pricing.ts` (`PricingRecommendResponse`, `ApiPricingError`, `TraceEntry`).

## Add UI primitives

```bash
npx shadcn@latest add card input label ...
```
