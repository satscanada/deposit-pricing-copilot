# CLAUDE.md — Claude Code Entry Point

> This file is the primary context document for Claude Code CLI.
> Read this first. Then read `docs/CLAUDE.md` for full project context.

---

## Quick Project Summary

Retail Deposit Pricing Copilot — a learning project.
Produces personalized term deposit rate = Base Rate + Spread.
Spread is calculated from a weighted relationship score (not pure additive).
Agents orchestrate. Tools calculate. Compliance always runs.

---

## Repo Layout (important paths only)

```
docs/CLAUDE.md                          ← Full context (read this too)
docs/quickstart.md                      ← Docker: start / stop / DB cleanup
docs/use_case_a_v2.md                   ← Spec and requirements
docs/DEVELOPMENT_PLAN.md                ← Phase plan and task list (through Phase 8)
docs/code_flow.md                       ← Code execution map + Mermaid (onboarding)
docs/presentation_site.md               ← Phase 7 — Vite/Tailwind explainer for Vercel
presentation/                           ← Phase 7 app (scaffold when starting 7.1)
frontend/                               ← Phase 5 product UI (Vite + shadcn; Docker nginx demo)
backend/adk_agents/                     ← ADK root_agent (`adk web adk_agents`)
backend/app/tools/pricing_calculator.py ← Deterministic tool (no LLM)
backend/app/agents/                     ← All agents
backend/app/mcp/                        ← MCP servers
backend/app/db/queries.py               ← All SQL (only place)
backend/config/pricing_policy_TD_1Y.json← Policy config
backend/tests/                          ← pytest tests
```

---

## Frequent Tasks

### Add a new signal to scoring
1. Add signal field to `CustomerSignals` model in `backend/app/models/customer.py`
2. Add DB column to `customer_signals` table (migration in `scripts/migrations/`)
3. Add weight to `pricing_policy_TD_1Y.json` under `signal_weights`
4. Update `calculate_score()` in `backend/app/tools/pricing_calculator.py`
5. Add unit test in `backend/tests/test_pricing_calculator.py`

### Add a new cap rule
1. Add cap definition to `pricing_policy_TD_1Y.json` under `caps`
2. Update `apply_caps()` in `pricing_calculator.py`
3. Add unit test covering the new cap
4. Update `CapContext` model if new fields are needed

### Add a new agent
1. Create `backend/app/agents/new_agent.py` with class `NewAgent`
2. Define `NewAgentInput` and `NewAgentOutput` Pydantic models in same file
3. Register in `orchestrator.py`
4. Add trace entry inside `run()` method

### Run tests
```bash
cd backend
uv run pytest tests/ -v
uv run pytest tests/test_pricing_calculator.py -v  # just calculator
uv run pytest tests/test_mcp_tools.py -v          # MCP queries + policy (Postgres tests need Docker on 5433)
```

### Run MCP servers (stdio)
From repo root (loads `.env`):
```bash
./scripts/run_mcp_postgres.sh
./scripts/run_mcp_filesystem.sh
```
Use an MCP client (e.g. MCP Inspector) to attach to stdio.

### Seed the database
```bash
uv run python scripts/seed_db.py
```

---

## What Claude Code Should NOT Do

- Do not add pgvector queries or embedding columns (not needed in Phase 1)
- Do not put math or SQL inside agent prompts
- Do not make the Compliance Agent optional or conditional
- Do not add Alembic — plain SQL migration files only
- Do not change the pricing formula structure without updating the spec first

---

## Testing Philosophy

- Pricing calculator tests must run without a database (pure unit tests)
- Use `pytest.mark.parametrize` for tier boundary tests (0, 19, 20, 39, 40... etc)
- Agent tests can use mocks for MCP calls
- Test the stale signal and missing signal defaults explicitly

---

## Environment Variables

```
DATABASE_URL=postgresql://pricing_user:pricing_pass@localhost:5433/pricing_copilot
# Phase 4+ LLM: all agent LLM calls go through LiteLLM (Phase 3A). Google AI Studio key lives on LiteLLM only.
LITELLM_BASE_URL=http://localhost:4000/v1   # LiteLLM OpenAI-compatible base (example)
LITELLM_API_KEY=sk-...                      # LiteLLM proxy key (master or virtual per LiteLLM docs)
LLM_MODEL=gemini/gemini-2.0-flash           # LiteLLM model id; change here or on proxy to swap models
PRICING_POLICY_DIR=./config
```

Copy `.env.example` to `.env` before running.
