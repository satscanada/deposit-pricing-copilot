# Retail Deposit Pricing Copilot

Learning project: **AI agent orchestration**, **MCP tools**, and **deterministic deposit pricing** in a retail banking context.  
**Formula:** `Final Rate = Base Rate + Personalized Spread` — spread from weighted relationship score → tier (see `docs/use_case_a_v2.md`).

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
| **Phase 5 — Frontend (React + Vite + shadcn)** | ✅ Complete — product UI + Docker `demo` profile |
| **Phase 6 — Polish** | 🔄 In progress — edge-case coverage ✅, audit verified ✅, README ✅ |

Authoritative task list: **`STATUS.md`**. Engineering plan: **`docs/DEVELOPMENT_PLAN.md`**. Code execution map: **`docs/code_flow.md`**. Architecture diagram: **`docs/architecture.md`**. Docker run/stop/clean: [`docs/quickstart.md`](docs/quickstart.md). LiteLLM setup: [`docs/litellm_setup.md`](docs/litellm_setup.md).

---

## Prerequisites

- Python **3.12+**
- [**uv**](https://docs.astral.sh/uv/) package manager
- **Docker** (PostgreSQL on port **5433**; optional full-stack demo via Compose `demo` profile)
- **Node.js 22+** and **npm** (for `frontend/` local dev only)

---

## Quick start

### 1. Clone

```bash
git clone https://github.com/rapidcoderx/deposit-pricing-copilot.git
cd deposit-pricing-copilot
```

### 2. Environment

```bash
cp .env.example .env
```

Open `.env` and set:

| Variable | Notes |
|----------|-------|
| `DATABASE_URL` | Use port **`5433`** — Docker maps Postgres `5432 → host 5433` (avoids clash with a local Postgres). Default: `postgresql://pricing_user:pricing_pass@localhost:5433/pricing_copilot` |
| `LITELLM_BASE_URL` | OpenAI-compatible base URL of your LiteLLM proxy, e.g. `http://127.0.0.1:4000/v1`. Leave blank to skip LLM (deterministic pipeline still works; explainability returns a fallback message). |
| `LITELLM_API_KEY` | LiteLLM master or virtual key (must match `LITELLM_MASTER_KEY` on the proxy). |
| `LLM_MODEL` | Model id **as exposed by the proxy** (`GET <base>/models`), e.g. `gemini-3-flash-preview`. Versioned bare ids like `gemini-2.0-flash` are auto-prefixed to `gemini/gemini-2.0-flash` by `settings.py`. |

> **Google AI Studio key goes on LiteLLM only** — never in the repo `.env`.

### 3. Start LiteLLM (required for explainability + ADK web)

See the **[LiteLLM runbook](#litellm-runbook)** section below for full instructions. Quick version:

```bash
export GOOGLE_API_KEY="your-google-ai-studio-key"
export LITELLM_MASTER_KEY="sk-local-dev-only"

docker run --rm -p 4000:4000 \
  -e GOOGLE_API_KEY -e LITELLM_MASTER_KEY \
  ghcr.io/berriai/litellm:main-latest --config /dev/null
```

> Skip this step if you only need deterministic pricing (no LLM explanation). The pipeline always returns a valid rate; explanation falls back to a `LLM_NOT_CONFIGURED` message.

### 4. Database

```bash
docker compose up -d
docker compose exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
  < scripts/migrations/001_initial_schema.sql
```

### 5. Backend dependencies

```bash
cd backend && uv sync
```

### 6. Seed personas (C001–C005)

From `backend/`:

```bash
uv run --env-file ../.env python ../scripts/seed_db.py
```

### 7. Start the API

From repo root:

```bash
./scripts/run_api.sh
```

Or from `backend/`:

```bash
uv run --env-file ../.env uvicorn app.main:app --reload
```

Health check → [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 8. Run tests

```bash
cd backend && uv run pytest
```

Tests run without Postgres or LiteLLM. Postgres-dependent tests auto-skip if DB is unreachable. Use `RUN_PRICING_E2E=1` to enable the full end-to-end pipeline test (needs both).

---

## Pricing API

**`POST /api/v1/pricing/recommend`**

```bash
curl -sS -X POST http://127.0.0.1:8000/api/v1/pricing/recommend \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"C004","product":"TD_1Y","tenor_months":12,"deposit_amount":"100000"}'
```

| Response | Meaning |
|----------|---------|
| **200** | Pricing fields (`final_rate`, `spread_tier`, `personalized_spread`, `reason_codes`, `score_breakdown`), plus `request_id`, `trace`, `explanation`, `next_best_action`. A row is appended to `pricing_audit` on success (write failure is logged; 200 is still returned). |
| **400** `CUSTOMER_NOT_FOUND` | `customer_id` not in DB |
| **400** `POLICY_NOT_FOUND` | No policy JSON for the requested product + tenor |
| **500** `PRICING_PIPELINE_FAILED` | Pipeline completed without producing `final_rate` |

Scripted check: `scripts/pricing_recommend_smoke.sh` (override `PRICING_API_BASE_URL` if needed).

---

## ADK Web (Phase 4)

Interactive LLM orchestration via ADK's built-in chat UI. Requires LiteLLM up and `.env` with `LITELLM_*`, `LLM_MODEL`, and `DATABASE_URL`.

```bash
cd backend
uv run --env-file ../.env adk web adk_agents
```

Select the **`deposit_pricing`** app. The root agent (`pricing_orchestrator`) routes through a `SequentialAgent` pipeline (same deterministic logic as the HTTP API).

> **Note:** The HTTP API does **not** use ADK `Runner` for persistence reasons — it calls the same ordered logic in-process (`pricing_adk_runner.py`). See `docs/code_flow.md`.

---

## Product UI (Phase 5)

```bash
cd frontend && npm install && npm run dev
```

Vite proxies `/api` → `http://127.0.0.1:8000`. Open the printed URL. Defaults to persona **C005** → should return **ELITE** tier with seeded data. See `frontend/README.md`.

---

## Full stack in Docker (optional)

From repo root (requires **uv** on the host for the seed step):

```bash
./scripts/docker_up.sh
```

- **UI:** [http://localhost:8080](http://localhost:8080)
- **API:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

The Compose `demo` profile builds the `api` and `frontend` services. When LiteLLM runs on the **host**, set `LITELLM_BASE_URL=http://host.docker.internal:4000/v1` in `.env` — `http://127.0.0.1:4000` points to the container itself, not the host.

---

## LiteLLM runbook

All LLM calls (agent explainability + ADK `LiteLlm`) route through a **LiteLLM proxy** so the Google AI Studio key never enters the backend environment.

### Start LiteLLM

**Option A — Docker (recommended)**

```bash
export GOOGLE_API_KEY="your-google-ai-studio-key"
export LITELLM_MASTER_KEY="sk-local-dev-only-change-me"

docker run --rm -p 4000:4000 \
  -e GOOGLE_API_KEY \
  -e LITELLM_MASTER_KEY \
  ghcr.io/berriai/litellm:main-latest \
  --config /dev/null
```

With a model config file (`litellm_config.yaml`):

```yaml
model_list:
  - model_name: gemini-flash
    litellm_params:
      model: gemini/gemini-2.0-flash
      api_key: os.environ/GOOGLE_API_KEY

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
```

```bash
docker run --rm -p 4000:4000 \
  -e GOOGLE_API_KEY -e LITELLM_MASTER_KEY \
  -v "$(pwd)/litellm_config.yaml:/app/config.yaml" \
  ghcr.io/berriai/litellm:main-latest \
  --config /app/config.yaml
```

**Option B — CLI (no Docker)**

```bash
pip install 'litellm[proxy]'
export GOOGLE_API_KEY="your-key"
export LITELLM_MASTER_KEY="sk-local-dev-only"
litellm --config /path/to/litellm_config.yaml
```

### Configure `.env` for the backend

```env
LITELLM_BASE_URL=http://127.0.0.1:4000/v1
LITELLM_API_KEY=sk-local-dev-only-change-me
LLM_MODEL=gemini-3-flash-preview
```

`LLM_MODEL` must match a model id the proxy exposes. List available models:

```bash
curl -sS http://127.0.0.1:4000/v1/models \
  -H "Authorization: Bearer sk-local-dev-only-change-me" | python3 -m json.tool
```

### Swap models without restarting the backend

Change `LLM_MODEL` in `.env` and restart the API (or reload settings). The backend never holds provider keys — swap the model on LiteLLM and update the env var.

```env
# Switch from preview model to a stable one:
LLM_MODEL=gemini/gemini-2.0-flash
```

Versioned bare ids (e.g. `gemini-2.0-flash`) are auto-prefixed by `settings.py`; proxy-only names (e.g. `gemini-3-flash-preview`) stay unchanged.

### Verify LiteLLM is working

```bash
./scripts/litellm_smoke.sh
# Optional: LITELLM_SMOKE_MAX_TOKENS=1024 ./scripts/litellm_smoke.sh
```

Or manually:

```bash
curl -sS http://127.0.0.1:4000/v1/chat/completions \
  -H "Authorization: Bearer sk-local-dev-only-change-me" \
  -H "Content-Type: application/json" \
  -d '{"model":"gemini/gemini-2.0-flash","messages":[{"role":"user","content":"Reply with: ok"}],"max_tokens":512}'
```

### Security note (March 2026)

`litellm==1.82.7` and `1.82.8` were compromised and removed from PyPI. This repo pins `litellm>=1.82.6,!=1.82.7,!=1.82.8`. The official **Docker proxy image** (`ghcr.io/berriai/litellm`) was not affected. See `docs/litellm_setup.md` for details.

---

## Testing

```bash
cd backend
uv run pytest                         # all tests (Postgres auto-skipped if not running)
uv run pytest tests/ -v               # verbose
uv run pytest tests/test_pricing_calculator.py -v  # calculator only (no DB, no LLM)
uv run pytest tests/test_mcp_tools.py -v           # MCP + queries (Postgres on :5433)
RUN_PRICING_E2E=1 uv run pytest tests/ -v          # full E2E (Postgres + LiteLLM)
```

| Test file | What it covers |
|-----------|----------------|
| `test_pricing_calculator.py` | All 5 tier boundaries, all 3 cap types, stale/missing/insufficient defaults — pure unit, no I/O |
| `test_edge_cases.py` | Every reason code (spec + internal), all 8 positive signal codes, combined defaults, pipeline end-to-end, API 200 with edge-case codes, audit failure resilience, staleness/tenure boundary precision |
| `test_pricing_audit.py` | `log_audit_from_context` arg mapping + None guards, caps label round-trip, Postgres JSONB field fidelity, INSUFFICIENT_HISTORY stored |
| `test_pricing_recommend_api.py` | API 400/500 error codes, 200 success shape; opt-in E2E |
| `test_customer_insight.py` | Staleness boundary, CUSTOMER_NOT_FOUND, stale flag; opt-in integration |
| `test_policy_agent.py` | POLICY_NOT_FOUND, success bundle, policy dir integration |
| `test_pricing_decision_agent.py` | Blocked paths, matches calculator output |
| `test_compliance_agent.py` | Segment cap, blocked on error, full pipeline match |
| `test_explainability_agent.py` | LLM_NOT_CONFIGURED fallback, mocked acompletion |
| `test_mcp_tools.py` | Policy file load, parse_audit_tool_args, Postgres queries (opt-in) |
| `test_root_agent.py` | ADK agent wiring, pipeline composition |

---

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/run_api.sh` | Start FastAPI with repo `.env` |
| `scripts/run_mcp_postgres.sh` | MCP stdio server: Postgres tools |
| `scripts/run_mcp_filesystem.sh` | MCP stdio server: policy JSON read |
| `scripts/litellm_smoke.sh` | Test LiteLLM `/v1/chat/completions` from `.env` |
| `scripts/pricing_personas_smoke.py` | C001–C005 tier + explanation (from `backend/` with `uv run --env-file ../.env`) |
| `scripts/pricing_recommend_smoke.sh` | `curl` `POST /recommend` for C004 |
| `scripts/docker_up.sh` | Postgres → migration → seed → `demo` profile (UI :8080, API :8000) |
| `scripts/docker_stop.sh` | `docker compose --profile demo down` |
| `scripts/docker_cleanup.sh` | SQL teardown + `down` (pass `-v` for volume wipe) |

---

## Project layout

```
backend/
├── app/
│   ├── main.py                   # FastAPI + routers
│   ├── api/v1/pricing.py         # POST /api/v1/pricing/recommend
│   ├── services/pricing_adk_runner.py  # Ordered pipeline (insight → policy → decision → compliance → explainability)
│   ├── agents/                   # ADK BaseAgent subclasses + *_logic.py
│   ├── tools/pricing_calculator.py     # Deterministic: score, tier, caps (no I/O)
│   ├── mcp/                      # postgres_mcp.py, filesystem_mcp.py (stdio servers)
│   ├── db/queries.py             # All SQL (only location)
│   ├── models/                   # Pydantic v2: Customer, PricingPolicy, PricingContext, …
│   └── core/settings.py          # Env: DATABASE_URL, LITELLM_*, LLM_MODEL
├── adk_agents/deposit_pricing/agent.py  # ADK root_agent (adk web entry)
├── config/pricing_policy_TD_1Y.json
└── tests/
frontend/                         # React + Vite + shadcn (Phase 5)
scripts/                          # Migrations, seed, smoke, Docker helpers
docs/                             # Spec, dev plan, code flow, architecture, LiteLLM runbook
```

Key docs:

| Doc | Purpose |
|-----|---------|
| `docs/use_case_a_v2.md` | Business rules, reason codes, API spec |
| `docs/DEVELOPMENT_PLAN.md` | Phase tasks |
| `docs/code_flow.md` | Module map, `PricingContext` write order, Mermaid flow + sequence |
| `docs/architecture.md` | System architecture diagrams |
| `docs/litellm_setup.md` | Full LiteLLM setup and troubleshooting |
| `docs/quickstart.md` | Docker start / stop / clean |

---

## Licence

Learning / demonstration project — add a licence if you distribute it.
