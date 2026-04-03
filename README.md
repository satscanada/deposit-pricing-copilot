# Retail Deposit Pricing Copilot

Learning project: **AI agent orchestration**, **MCP tools**, and **deterministic deposit pricing** in a retail banking context.  
**Formula:** `Final Rate = Base Rate + Personalized Spread` (spread from weighted relationship score → tier; see `docs/use_case_a_v2.md`).

**Repository:** [github.com/rapidcoderx/deposit-pricing-copilot](https://github.com/rapidcoderx/deposit-pricing-copilot)

---

## Status

| Phase | State |
|--------|--------|
| **Phase 1 — Foundation** | ✅ Complete |
| **Phase 2 — Pricing calculator** | ✅ Complete |
| **Phase 3 — MCP servers** | ✅ Complete |
| **Phase 3A — LiteLLM gateway** | ✅ Complete |
| **Phase 4 — ADK agents + `adk web` + pricing HTTP API** | ✅ Complete (`POST /api/v1/pricing/recommend`, persona + curl smokes) |
| **Phase 5 — Frontend (React + Vite + shadcn)** | ✅ Complete — product UI + Docker `demo` profile; see § Product UI below |

Authoritative task list: **`STATUS.md`**. Engineering plan: **`docs/DEVELOPMENT_PLAN.md`**. Code execution map: **`docs/code_flow.md`**. Onboarding: **`PROJECT_GUIDE.md`**. **Docker run/stop/clean:** [`docs/quickstart.md`](docs/quickstart.md). **LiteLLM:** [`docs/litellm_setup.md`](docs/litellm_setup.md).

---

## Prerequisites

- Python **3.12+**
- [**uv**](https://docs.astral.sh/uv/) package manager
- **Docker** (PostgreSQL; optional full-stack demo via Compose `demo` profile)
- **Node.js 22+** and **npm** (for `frontend/` local dev only — not required if you only use Docker for the UI)

---

## Quick start

1. **Clone**

   ```bash
   git clone https://github.com/rapidcoderx/deposit-pricing-copilot.git
   cd deposit-pricing-copilot
   ```

2. **Environment**

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:

   - **`DATABASE_URL`** — must use host port **`5433`** (Docker maps Postgres `5432` → host `5433` so it does not clash with a local Postgres on `5432`).
   - **`LITELLM_BASE_URL`**, **`LITELLM_API_KEY`**, **`LLM_MODEL`** — app LLM traffic goes through **LiteLLM** (OpenAI-compatible `/v1/chat/completions`); keep the Google AI Studio key on the LiteLLM config only. **`LLM_MODEL`** must match a model id from **`GET <LITELLM_BASE_URL>/models`** (e.g. `http://127.0.0.1:4000/v1/models` when base is `…/v1`). See `.env.example` and `docs/litellm_setup.md`. Settings may normalize versioned bare ids like `gemini-2.0-flash` → `gemini/gemini-2.0-flash`; proxy-only names stay unchanged.

3. **Database**

   ```bash
   docker compose up -d
   docker compose exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
     < scripts/migrations/001_initial_schema.sql
   ```

4. **Backend dependencies**

   ```bash
   cd backend && uv sync
   ```

5. **Seed personas (C001–C005)**

   ```bash
   uv run --env-file ../.env python ../scripts/seed_db.py
   ```

6. **API**

   From repo root:

   ```bash
   ./scripts/run_api.sh
   ```

   Or from `backend/`:

   ```bash
   uv run --env-file ../.env uvicorn app.main:app --reload
   ```

   Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

   **Pricing recommendation** (seeded DB + LiteLLM for explainability):

   - **Endpoint:** `POST /api/v1/pricing/recommend`
   - **Body:** `customer_id`, `product`, `tenor_months`, `deposit_amount` (optional `user_id`, `session_id`)
   - **Success (200):** calculator fields (`final_rate`, `spread_tier`, `reason_codes`, …) plus `request_id`, `trace`, `next_best_action`. A row is appended to **`pricing_audit`** on success (audit write failures are logged; the JSON response is still returned).
   - **Errors (structured JSON):** `400` with `code` `CUSTOMER_NOT_FOUND` or `POLICY_NOT_FOUND`; `500` with `code` `PRICING_PIPELINE_FAILED` and `trace` if no `final_rate` after the pipeline.

   Example:

   ```bash
   curl -sS -X POST http://127.0.0.1:8000/api/v1/pricing/recommend \
     -H "Content-Type: application/json" \
     -d '{"customer_id":"C004","product":"TD_1Y","tenor_months":12,"deposit_amount":"100000"}'
   ```

   Scripted check: `scripts/pricing_recommend_smoke.sh` (optional `PRICING_API_BASE_URL`).

7. **Tests**

   ```bash
   cd backend && uv run pytest
   ```

8. **ADK Web (Phase 4)** — orchestrator + pricing pipeline

   Requires **LiteLLM** up and `.env` with `LITELLM_*`, `LLM_MODEL`, and `DATABASE_URL` (Postgres seeded).

   ```bash
   cd backend
   uv run --env-file ../.env adk web adk_agents
   ```

   Open the UI, select the **`deposit_pricing`** app. The root agent (`pricing_orchestrator`) uses **LiteLLM** (`LiteLlm` with OpenAI-compatible provider when `LITELLM_BASE_URL` is set); the deterministic chain runs inside **`pricing_pipeline`** (`SequentialAgent`). The **HTTP API** does not use ADK `Runner` for persistence reasons — it calls the same ordered logic as the pipeline in-process (`pricing_adk_runner`); see **`docs/code_flow.md`**.

9. **Product UI (Phase 5)** — React + Vite + shadcn (`frontend/`)

   With **Postgres seeded** and **FastAPI** on port **8000** (and **LiteLLM** for explanations):

   ```bash
   cd frontend && npm install && npm run dev
   ```

   Open the printed dev URL (Vite proxies `/api` → `http://127.0.0.1:8000`). The form defaults to persona **C005**; submit or use **Run C005 → ELITE (one click)** — seeded data should return **ELITE** tier (Phase 5.6 smoke). See **`frontend/README.md`**.

10. **Full stack in Docker (optional)** — Postgres + API + static UI

    From repo root (requires **uv** on the host for the seed step):

    ```bash
    ./scripts/docker_up.sh
    ```

    - **UI:** [http://localhost:8080](http://localhost:8080) (nginx → `api:8000` for `/api/...`)
    - **API:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

    Compose file: **`docker compose --profile demo`** starts services `api` and `frontend` (see `docker-compose.yml`). **LiteLLM on the host:** in `.env`, point `LITELLM_BASE_URL` at `http://host.docker.internal:4000/v1` (Linux: `extra_hosts` is set for `host.docker.internal` on the API service). Plain `http://127.0.0.1:4000` **does not** work from inside the API container.

---

## Useful scripts

| Script | Purpose |
|--------|---------|
| `scripts/run_api.sh` | Start FastAPI with repo `.env` |
| `scripts/run_mcp_postgres.sh` | MCP stdio server: Postgres tools (`get_customer_signals`, `log_pricing_decision`) |
| `scripts/run_mcp_filesystem.sh` | MCP stdio server: `get_pricing_policy` (read-only policy JSON) |
| `scripts/litellm_smoke.sh` | After LiteLLM is up: test `/v1/chat/completions` using `.env`; optional `LITELLM_SMOKE_MAX_TOKENS` (default 512) |
| `scripts/pricing_personas_smoke.py` | Phase 4.7: C001–C005 tier + explanation (run from `backend/` with `uv run --env-file ../.env python ../scripts/pricing_personas_smoke.py`) |
| `scripts/pricing_recommend_smoke.sh` | Phase 4.9: `curl` `POST /api/v1/pricing/recommend` for C004 (needs uvicorn; override `PRICING_API_BASE_URL` if needed) |
| `scripts/docker_up.sh` | Docker: Postgres → migration → seed → `demo` profile (UI :8080, API :8000); uses repo **`.env`** for Compose (`--env-file`) and seeding. `--postgres-only` skips API/UI. |
| `scripts/docker_stop.sh` | `docker compose --profile demo down` (optional args, e.g. `-v` to remove volumes). |
| `scripts/docker_cleanup.sh` | Runs `db_teardown.sql` if Postgres is up, then `down` (pass `-v` for full volume wipe). |
| `scripts/compose_demo.sh` | Same as `docker_up.sh` (wrapper) |
| `scripts/phase1_smoke.sh` | Compose up → schema if needed → seed → uvicorn → `curl /health` |
| `scripts/db_teardown.sh` | Drop app tables (then re-run migration SQL) |

---

## Project layout (high level)

- `backend/app/` — FastAPI app, settings, Pydantic models, `mcp/` (stdio MCP servers), `db/queries.py`, `agents/`  
- `backend/adk_agents/` — ADK `adk web` entry (`deposit_pricing/agent.py` → `root_agent`)  
- `backend/config/` — `pricing_policy_TD_1Y.json`  
- `frontend/` — Product UI (Vite, shadcn); production build served by nginx in Compose `demo` profile  
- `scripts/` — migrations, seed, smoke, API runner, `docker_up.sh`  
- `docs/` — spec, development plan, architecture  

---

## Licence

Learning / demonstration project — add a licence if you distribute it.
