# Retail Deposit Pricing Copilot

Learning project: **AI agent orchestration**, **MCP tools**, and **deterministic deposit pricing** in a retail banking context.  
**Formula:** `Final Rate = Base Rate + Personalized Spread` (spread from weighted relationship score → tier; see `docs/use_case_a_v2.md`).

**Repository:** [github.com/rapidcoderx/deposit-pricing-copilot](https://github.com/rapidcoderx/deposit-pricing-copilot)

---

## Status

| Phase | State |
|--------|--------|
| **Phase 1 — Foundation** | ✅ Complete (DB, policy JSON, Pydantic models, FastAPI `/health`, seed scripts) |
| **Phase 2 — Pricing calculator** | ✅ Complete — see `STATUS.md` |
| **Phase 3+ — MCP, LiteLLM, agents** | See `STATUS.md` / `docs/DEVELOPMENT_PLAN.md` |

Authoritative task list: **`STATUS.md`**. Engineering plan: **`docs/DEVELOPMENT_PLAN.md`**. Onboarding: **`PROJECT_GUIDE.md`**. **LiteLLM (manual):** [`docs/litellm_setup.md`](docs/litellm_setup.md).

---

## Prerequisites

- Python **3.12+**
- [**uv**](https://docs.astral.sh/uv/) package manager
- **Docker** (for PostgreSQL)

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
   - **`LITELLM_BASE_URL`**, **`LITELLM_API_KEY`**, **`LLM_MODEL`** — backend talks to **LiteLLM** from Phase 4 onward (Phase 3A: run LiteLLM with your Google AI Studio key on the proxy only). See `docs/DEVELOPMENT_PLAN.md` Phase 3A.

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

7. **Tests**

   ```bash
   cd backend && uv run pytest
   ```

---

## Useful scripts

| Script | Purpose |
|--------|---------|
| `scripts/run_api.sh` | Start FastAPI with repo `.env` |
| `scripts/run_mcp_postgres.sh` | MCP stdio server: Postgres tools (`get_customer_signals`, `log_pricing_decision`) |
| `scripts/run_mcp_filesystem.sh` | MCP stdio server: `get_pricing_policy` (read-only policy JSON) |
| `scripts/litellm_smoke.sh` | After LiteLLM is up: test `/v1/chat/completions` using `.env`; optional `LITELLM_SMOKE_MAX_TOKENS` (default 512) |
| `scripts/phase1_smoke.sh` | Compose up → schema if needed → seed → uvicorn → `curl /health` |
| `scripts/db_teardown.sh` | Drop app tables (then re-run migration SQL) |

---

## Project layout (high level)

- `backend/app/` — FastAPI app, settings, Pydantic models, `mcp/` (stdio MCP servers), `db/queries.py`  
- `backend/config/` — `pricing_policy_TD_1Y.json`  
- `scripts/` — migrations, seed, smoke, API runner  
- `docs/` — spec, development plan, architecture  

---

## Licence

Learning / demonstration project — add a licence if you distribute it.
