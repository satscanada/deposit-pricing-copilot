# Postman — Pricing recommendation API

## Files

| File | Purpose |
|------|---------|
| [`deposit-pricing-copilot.postman_collection.json`](deposit-pricing-copilot.postman_collection.json) | Collection: `GET /health` + separate `POST …/recommend` requests for **C001–C005** (plus one example with `user_id` / `session_id`). |

## Import

1. Postman → **Import** → choose `deposit-pricing-copilot.postman_collection.json`.
2. Open the collection → **Variables** tab → set **`baseUrl`**:
   - Local API: `http://127.0.0.1:8000` (after `uvicorn` per README).
   - Docker demo UI via nginx: use your site origin if `/api` is proxied to the same host (e.g. `http://localhost:8080`) — then set **`baseUrl`** to that origin; paths are `/api/v1/...` only if your gateway strips `/api` — **this collection uses full path** `/api/v1/pricing/recommend` on `baseUrl`. For nginx demo, `baseUrl` is typically `http://localhost:8080` and the request URL becomes `http://localhost:8080/api/v1/pricing/recommend`.

## Prerequisites

- Postgres migrated + **seeded** (`scripts/migrations/001_initial_schema.sql`, `scripts/seed_db.py`) so **C001–C005** exist.
- For full responses with explanation: **LiteLLM** up and `LITELLM_*` / `LLM_MODEL` set on the API (see project README).

## Responses

- **200:** JSON with `final_rate`, `spread_tier`, `trace`, `explanation`, etc.
- **400:** `CUSTOMER_NOT_FOUND` or `POLICY_NOT_FOUND`.
- **500:** `PRICING_PIPELINE_FAILED` if the pipeline could not produce `final_rate`.
