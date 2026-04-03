# CLAUDE.md — Deposit Pricing Copilot

This file gives Claude Code (and Claude in VSCode) full context on the project.
Read this before touching any file.

---

## What This Project Is

A **learning project** to understand AI agent orchestration, MCP tool patterns,
and deterministic pricing logic in a retail banking context.

The system produces a personalized term deposit rate recommendation for a customer
based on their relationship signals (balance, transactions, product holdings, tenure).

---

## Core Formula

```
Final Rate = Base Rate + Personalized Spread
```

- Base Rate → from pricing policy JSON (product + tenor)
- Personalized Spread → from weighted relationship score mapped to tier

---

## Critical Design Rules

1. **Pricing Calculator is deterministic** — no LLM, pure Python, fully unit-testable
2. **Compliance Agent always runs** — caps validation is never skipped
3. **Agents orchestrate, tools calculate** — no math inside agent prompts
4. **Missing/stale signals return defaults** — never raise errors on absent data
5. **Every decision is logged** — pricing_audit table is append-only
6. **No raw SQL exposed** — all DB access goes through MCP tools or query layer

---

## Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| API | FastAPI + Pydantic v2 |
| Database | PostgreSQL 16 |
| LLM | **[LiteLLM](https://github.com/BerriAI/litellm)** proxy — Google AI Studio key **on LiteLLM only**; app uses `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LLM_MODEL` (see **docs/DEVELOPMENT_PLAN.md** Phase 3A) |
| Agent Framework | Google ADK (adk run / adk web) |
| LLM client | ADK **`LiteLlm`** targeting LiteLLM OpenAI-compatible API (not direct `google-genai` for agent LLM calls) |
| MCP | Custom servers: postgres_mcp, filesystem_mcp |
| Product frontend | React + Vite + shadcn/ui (`frontend/`, Phase 5) |
| Presentation site | React + Vite + Tailwind (`presentation/`, Phase 7 — Vercel static explainer, not the product UI) |
| Package manager | uv |
| Linting | ruff + mypy |
| Testing | pytest |

---

## Session and Context Management

Four distinct context problems — four different solutions.
**Read `docs/session_context_architecture.md` before Phase 4.**

Quick reference:

| Context Problem | Solution | Where |
|---|---|---|
| Data flowing between agents in one request | `PricingContext` Pydantic object | Passed through ADK session state |
| Follow-up questions in same UI session | `InMemorySessionService` + `last_pricing_result` only | ADK session service |
| Cross-day / permanent history | `pricing_audit` table query | PostgreSQL — not session store |
| Keeping Gemini calls small | Structured summary only — never raw data | Explainability Agent prompt |

**Key rules:**
- Agents never pass data via return values — always through `PricingContext`
- Never send raw DB records to Gemini — send computed summary (~500 tokens max)
- Never accumulate history in session state — only `last_pricing_result`
- `InMemorySessionService` is sufficient for MVP — no Redis, no session DB

---



This project uses **Edictum** as the guardrails layer for agent tool calls.

**Planned in Phase 8** (post-MVP) — documented early so it is not an afterthought.

The core problem: LLMs can be prompted or injected into calling tools they
should not call, even if the system prompt says otherwise. Edictum enforces
deterministic YAML contracts *outside* the model — the agent cannot bypass them.

Four contracts are pre-defined for this system:
- Customer scope (agent can only fetch the requested customer)
- Audit log integrity (final rate cannot be modified before logging)
- Session call cap (runaway loop protection)
- Policy file read-only (filesystem MCP cannot write)

See `docs/guardrails_edictum.md` for full context and contract definitions.
`pip install edictum` when ready to implement.

---



This project uses **Google ADK** (`adk run` / `adk web`) as the agent runner.

ADK has a specific agent contract — agents are NOT freeform async classes.
They must follow the ADK `Agent` base class pattern:

```python
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

root_agent = Agent(
    name="orchestrator",
    model=LiteLlm(
        model=os.getenv("LLM_MODEL"),  # LiteLLM route id, e.g. gemini/gemini-2.0-flash
        # base_url / api_key: from env per ADK LiteLlm docs — point at LiteLLM, not Google directly
    ),
    description="Routes pricing requests and coordinates agent flow.",
    instruction="...",
    tools=[...],
    sub_agents=[...]
)
```

**Key ADK conventions to follow:**
- **`root_agent`:** `backend/adk_agents/deposit_pricing/agent.py` (lazy export); shim `backend/agent.py`. Run **`adk web adk_agents`** from `backend/` (see README).
- Sub-agents are composed via `sub_agents=[...]` on the parent, not called directly
- Tools are plain Python functions decorated with `@tool` or passed as callables
- `adk web` gives a built-in chat UI — use this before building the custom React frontend
- **LiteLLM must be running** for LLM steps; `LLM_MODEL` + LiteLLM URL/key from settings — never hardcode

**Model choice:** set on LiteLLM and/or `LLM_MODEL` (e.g. `gemini/gemini-2.0-flash` vs `gemini/gemini-2.5-pro`). Update **Decisions Log** in `STATUS.md` when you standardize.



```
Orchestrator
  → Customer Insight Agent  (calls postgres_mcp)
  → Policy Agent            (calls filesystem_mcp)
  → Pricing Decision Agent  (calls pricing_calculator tool — deterministic)
  → Compliance Agent        (applies caps — deterministic, always runs)
  → Explainability Agent    (generates explanation + NBA — Gemini via ADK)
```

Do not add a fixed number of agents. The orchestrator decides which agents to invoke.

---

## Pricing Score Model

Signals are weighted (not purely additive):

| Signal | Condition | Points |
|---|---|---|
| avg_monthly_balance | >= 100K | 30 |
| has_investment_product | true | 20 |
| product_holding_count | >= 3 | 15 |
| intl_remittance_count | >= 2 | 10 |
| salary_credit_count | >= 3 | 10 |
| local_transfer_count | >= 10 | 5 |
| tenure_months | > 24 | 5 |
| customer_segment | PREMIUM | 5 |

Score maps to tier → tier maps to spread (defined in policy JSON).

---

## Stale / Missing Signal Handling

- Signal data older than 90 days → treat signal score as 0, add `STALE_DATA` reason code
- Account tenure < 3 months → return spread 0.00 with `INSUFFICIENT_HISTORY`
- Missing balance → treat as 0, add `BALANCE_UNAVAILABLE`
- Customer not found → return 400 with `CUSTOMER_NOT_FOUND`
- Policy not found → return 400 with `POLICY_NOT_FOUND`

**Always return a valid response. Never propagate raw exceptions to the API.**

---

## File Locations

| What | Where |
|---|---|
| Use case spec | `docs/use_case_a_v2.md` |
| Dev plan | `docs/DEVELOPMENT_PLAN.md` |
| Docker quickstart | `docs/quickstart.md` |
| Presentation spec (Phase 7) | `docs/presentation_site.md` |
| Code flow (developers) | `docs/code_flow.md` |
| Pricing policy | `backend/config/pricing_policy_TD_1Y.json` |
| Product UI | `frontend/` (`POST /api/v1/pricing/recommend` via Vite proxy or nginx in Docker) |
| Deterministic tool | `backend/app/tools/pricing_calculator.py` |
| Agents | `backend/app/agents/` |
| MCP servers | `backend/app/mcp/` |
| DB queries | `backend/app/db/queries.py` |
| Pydantic models | `backend/app/models/` |

---

## When Writing Code

- Always use Pydantic v2 model syntax (`model_config`, `model_validator`)
- Always type-hint function signatures fully
- Agents return structured Pydantic models, never raw dicts
- Use `async/await` throughout (FastAPI async handlers, async DB queries)
- Tests go in `backend/tests/`, one file per module
- The pricing calculator must be pure functions — no side effects, no DB calls
- If you change the **pricing execution path** (agents, orchestrator, `PricingContext`, pricing routes, calculator boundaries, or pipeline DB/MCP usage), update **`docs/code_flow.md`** in the same change

---

## Running the Project

```bash
# From repository root (unless noted)
docker compose up -d

docker compose exec -T postgres psql -U pricing_user -d pricing_copilot -v ON_ERROR_STOP=1 \
  < scripts/migrations/001_initial_schema.sql

cd backend && uv sync

# Seed / API: pass repo `.env` (DATABASE_URL localhost:5433). For Phase 4+ agents: LiteLLM up + LITELLM_* / LLM_MODEL in `.env` (see DEVELOPMENT_PLAN Phase 3A).
uv run --env-file ../.env python ../scripts/seed_db.py
uv run --env-file ../.env uvicorn app.main:app --reload
# Or from repo root: ./scripts/run_api.sh

# ADK Web (Phase 4): LiteLLM up + .env
# uv run --env-file ../.env adk web adk_agents

# Product UI (Phase 5): from repo root, API on :8000
# cd frontend && npm install && npm run dev

# Full stack Docker demo: ./scripts/docker_up.sh → UI http://localhost:8080

uv run pytest
```

---

## What NOT to Do

- Do not hardcode the number of agents
- Do not put pricing math inside agent prompts or Gemini calls
- Do not expose raw SQL through the API
- Do not make the Compliance Agent optional
- Do not skip logging to pricing_audit
- Do not add pgvector or semantic search unless explicitly asked
