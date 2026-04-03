# Development Plan — Retail Deposit Pricing Copilot

## Project Overview

**Goal:** Learning project to understand AI agent orchestration, MCP tool patterns,
and deterministic pricing logic in a retail banking context.

**Stack:**
- Backend: Python 3.12+, FastAPI, Pydantic v2
- Database: PostgreSQL 16 (pgvector-ready)
- Agent Framework: Google ADK (adk run / adk web)
- **LLM gateway: [LiteLLM](https://github.com/BerriAI/litellm)** (self-hosted proxy)
  - **Google AI Studio API key lives only on the LiteLLM service** (not in the backend app for production-style runs).
  - Backend / ADK call LiteLLM’s **OpenAI-compatible API** (`base_url` + proxy key); **model id** is whatever LiteLLM is configured to route (e.g. `gemini/gemini-2.0-flash`). Change models by updating LiteLLM config or the env model string—no Google key rotation in the app.
- LLM SDK: ADK **`LiteLlm`** (and related client config) targeting LiteLLM; direct `google-genai` only if you add an optional dev bypass (not the default path in this plan).
- MCP: Custom MCP servers (filesystem + PostgreSQL)
- Frontend: React + Vite + shadcn/ui
- Dev Tools: uv, ruff, mypy, pytest

---

## Repository Structure

```
deposit-pricing-copilot/
├── .cursor/                    ← Cursor rules
│   └── rules/
│       ├── general.mdc
│       ├── backend.mdc
│       ├── agents.mdc
│       └── database.mdc
├── docs/
│   ├── quickstart.md             ← Docker start / stop / cleanup
│   ├── use_case_a_v2.md        ← Use case spec (source of truth)
│   ├── DEVELOPMENT_PLAN.md     ← This file
│   ├── CLAUDE.md               ← Claude Code context
│   └── architecture.md
├── backend/
│   ├── app/
│   │   ├── main.py                 ← FastAPI app + GET /health (Phase 1)
│   │   ├── core/
│   │   │   └── settings.py         ← pydantic-settings, loads repo `.env`
│   │   ├── api/                    ← Phase 4+ (pricing routes)
│   │   ├── agents/                 ← Phase 4+
│   │   ├── tools/
│   │   │   ├── pricing_calculator.py   ← Phase 2 (deterministic, no LLM)
│   │   │   └── mock_data_generator.py
│   │   ├── mcp/                    ← Phase 3 (postgres_mcp.py, filesystem_mcp.py)
│   │   ├── models/                 ← Phase 1 (Customer, signals, policy, pricing API models)
│   │   └── db/                     ← Phase 3 queries.py (asyncpg; no other SQL)
│   ├── config/
│   │   └── pricing_policy_TD_1Y.json
│   ├── tests/
│   │   ├── test_health.py
│   │   ├── test_policy_json.py
│   │   ├── test_pricing_calculator.py  ← Phase 2
│   │   ├── test_mcp_tools.py           ← Phase 3
│   │   ├── test_compliance.py
│   │   └── test_agents.py
│   ├── agent.py                    ← Shim → adk_agents (Phase 4.6)
├── adk_agents/                 ← ADK web/run: deposit_pricing/agent.py → root_agent
│   └── pyproject.toml
├── frontend/                       ← Phase 5 product UI (Vite + shadcn; `Dockerfile` + nginx for compose demo)
├── presentation/                   ← Phase 7 — Vite + React + Tailwind explainer (Vercel)
├── scripts/
│   ├── migrations/
│   │   └── 001_initial_schema.sql
│   ├── seed_db.py
│   ├── db_teardown.sql
│   ├── db_teardown.sh
│   ├── docker_up.sh                ← Postgres → migrate → seed → `docker compose --profile demo up` (uses `.env`)
│   ├── docker_stop.sh              ← `compose down` (demo profile)
│   ├── docker_cleanup.sh           ← `db_teardown.sql` + `down` (optional `-v` volumes)
│   ├── compose_demo.sh             ← Wrapper → `docker_up.sh`
│   ├── run_api.sh
│   ├── run_mcp_postgres.sh
│   ├── run_mcp_filesystem.sh
│   └── phase1_smoke.sh
├── docker-compose.yml              ← Postgres always; `demo` profile: API (`backend/Dockerfile`) + static UI
├── README.md
├── STATUS.md
└── .env.example                    ← LITELLM_* + LLM model id (see Phase 3A)
```

---

## Phase Breakdown

When a **phase is fully complete** in `STATUS.md`, update **`CURSOR_START.md`** so the primary
Cursor paste prompt targets the **next** phase (see **## After each phase ends** in that file).
That keeps onboarding prompts in sync without manual reminders.

### Phase 1 — Foundation (Week 1) ✅ **COMPLETE** (2026-03-24)
**Goal:** PostgreSQL running, schema seeded, policy config file in place.

Tasks:
- [x] Set up uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest)
- [x] Docker Compose with PostgreSQL 16 (`pgvector/pgvector:pg16`; host port **5433** to avoid local Postgres on 5432)
- [x] Create DB schema (customers, customer_signals, pricing_audit) — `scripts/migrations/001_initial_schema.sql`
- [x] Seed 5 customer personas (C001–C005) — `scripts/seed_db.py`
- [x] Create `backend/config/pricing_policy_TD_1Y.json`
- [x] Write Pydantic models (`Customer`, `CustomerSignals`, `PricingRequest`, `PricingResponse`, `PricingPolicy` + tier/caps types)
- [x] Basic FastAPI app with health endpoint — `backend/app/main.py`
- [x] `.env.example` + settings; helper scripts `scripts/run_api.sh`, `scripts/phase1_smoke.sh`; DB teardown `scripts/db_teardown.*`

**Verification:** `cd backend && uv run pytest` (health + policy JSON tests). Full stack: `./scripts/phase1_smoke.sh` (requires repo `.env` with `DATABASE_URL` using `localhost:5433`).

Deliverable: `docker compose up` → DB seeded → `GET /health` returns 200 ✓

---

### Phase 2 — Pricing Calculator Tool (Week 1–2) ✅ **COMPLETE** (2026-03-24)
**Goal:** Deterministic pricing tool, fully tested, no LLM dependency.

Tasks:
- [x] Implement `calculate_score()` — evaluate signals against weight conditions
- [x] Implement `map_score_to_tier()` — score band → tier → spread
- [x] Implement `apply_caps()` — max_spread, segment_cap, product_cap
- [x] Implement `handle_defaults()` — stale/missing signal logic
- [x] Generate reason_codes from active signals
- [x] Unit tests: 10+ cases covering all tiers, edge cases, caps, staleness

Deliverable: `pytest tests/test_pricing_calculator.py` → all green ✓

---

### Phase 3 — MCP Servers (Week 2) ✅ **COMPLETE** (2026-03-24)
**Goal:** Two working MCP servers — PostgreSQL and filesystem.

Tasks:
- [x] PostgreSQL MCP: `get_customer_signals(customer_id)` tool
- [x] PostgreSQL MCP: `log_pricing_decision(...)` tool
- [x] Filesystem MCP: `get_pricing_policy(product, tenor)` tool
- [x] Test both MCP servers standalone (`tests/test_mcp_tools.py`, `scripts/run_mcp_*.sh`)

Deliverable: MCP tools callable independently, returning correct data ✓

---

### Phase 3A — LiteLLM gateway (Week 2) ✅ **COMPLETE** (2026-03-24)
**Goal:** LiteLLM running locally (or in Compose), Google key held by the proxy only, backend verified against it before any ADK LLM work.

**Manual setup guide:** [`docs/litellm_setup.md`](litellm_setup.md) · **Smoke test:** `scripts/litellm_smoke.sh` (after `.env` is filled).

**Integration rule (Phase 4+):** All **LLM** traffic (orchestrator / explainability) goes **through LiteLLM**. Deterministic pricing and MCP stay unchanged.

Tasks:
- [x] Run LiteLLM (Docker Compose service or documented `litellm` CLI) with config that registers **Gemini via Google AI Studio** (key only in LiteLLM env / config file — not committed)
- [x] Add repo **`.env.example`** entries: `LITELLM_BASE_URL`, `LITELLM_API_KEY` (proxy master or virtual key per LiteLLM docs), `LLM_MODEL` (LiteLLM route name, e.g. `gemini/gemini-2.0-flash`) — align `backend/app/core/settings.py` when implementing
- [x] Smoke test: HTTP call to LiteLLM OpenAI-compatible **`/v1/chat/completions`** (or equivalent) with the chosen model → successful response (script under `scripts/` or pytest marked optional)
- [x] Document in **README** (or `docs/`): start order Postgres → LiteLLM → backend; how to swap `LLM_MODEL` without touching the Google key in the app

Deliverable: With LiteLLM up, smoke test passes; team can change model via LiteLLM + `LLM_MODEL` only ✓

---

### Phase 4 — Agent Orchestration (Week 2–3) ✅ **COMPLETE** (2026-03-28)
**Goal:** Full agent chain end-to-end via API; **LLM calls use LiteLLM** (OpenAI-compatible), not direct Google key from the backend.

Tasks:
- [x] Read `docs/session_context_architecture.md` before agent code (PricingContext, session rules) ✅ 2026-03-24
- [x] Orchestrator Agent — `pricing_orchestrator` (`Agent` + `LiteLlm` from settings); delegates to `pricing_pipeline` ✅ 2026-03-24
- [x] Customer Insight Agent — PostgreSQL via `queries`/pool, freshness (no LLM) ✅ 2026-03-24
- [x] Policy Agent — policy JSON from disk (no LLM) ✅ 2026-03-24
- [x] Pricing Decision Agent — pricing calculator tool, defaults (no LLM) ✅ 2026-03-24
- [x] Compliance Agent — caps (always runs; no LLM) ✅ 2026-03-24
- [x] Explainability Agent — **LLM via LiteLLM** (`litellm.acompletion` + summary) ✅ 2026-03-24
- [x] Wire all agents in `SequentialAgent` `pricing_pipeline`; root **LiteLlm** from `LITELLM_*` + `LLM_MODEL` ✅ 2026-03-24
- [x] `adk web` / integration smoke: **LiteLLM must be running**; C001–C005 tier + explanation — automated via `scripts/pricing_personas_smoke.py` (same pipeline as API); manual `adk web` still per README ✅ 2026-03-28
- [x] FastAPI: `POST /api/v1/pricing/recommend` (runs same ordered logic as `pricing_pipeline`) ✅ 2026-03-28
- [x] Return structured response including trace + `pricing_audit` on success ✅ 2026-03-28

Deliverable: `curl POST /api/v1/pricing/recommend` → full JSON with trace, with LiteLLM in the loop for LLM steps

---

### Phase 5 — Frontend (Week 3) ✅ **COMPLETE** (2026-03-28)
**Goal:** Working UI with input, output, and trace panels. (Browser talks to **FastAPI only**; LLM still server-side via LiteLLM.)

Tasks:
- [x] React + Vite + shadcn/ui setup ✅ 2026-03-28
- [x] PricingInput component (customer, product, amount, tenor) ✅ 2026-03-28
- [x] PricingOutput component (rate, tier badge, score breakdown, explanation) ✅ 2026-03-28
- [x] TracePanel component (agent steps, MCP calls, timing) ✅ 2026-03-28
- [x] Connect to backend API ✅ 2026-03-28
- [x] Handle loading / error states ✅ 2026-03-28
- [x] E2E demo: C005 → ELITE + Docker Compose `demo` profile (`docker_up.sh` / `compose_demo.sh`) ✅ 2026-03-28

Deliverable: UI end-to-end demo with trace visible; **`./scripts/docker_up.sh`** → http://localhost:8080

---

### Phase 6 — Polish and Learning Review (Week 4)
**Goal:** Clean code, documented learnings, demo-ready.

**Ongoing documentation:** Task **6.5** created [`docs/code_flow.md`](code_flow.md). That file is **living documentation**: any future change that alters how code executes the pricing pipeline (agents, `root_agent`, FastAPI pricing routes, `PricingContext` fields, calculator boundaries, `queries.py` / MCP usage in-path) must include an update to `docs/code_flow.md` (prose + Mermaid) in the **same change** as the code. Treat omissions as incomplete tasks.

Tasks:
- [ ] Audit log verified (pricing_audit table populated)
- [ ] All edge cases handled (INSUFFICIENT_HISTORY, STALE_DATA, etc.)
- [ ] README with setup instructions (**include LiteLLM**: compose profile or runbook, env vars, model swap)
- [ ] Architecture diagram (in-repo; Phase 7 can surface a richer version on Vercel)
- [x] **`docs/code_flow.md`** — developer walkthrough: repo map, `PricingContext` field ownership, Mermaid package flow + sequence (pricing path); **update this file whenever the pipeline code changes** (same PR/session) ✅ 2026-03-24
- [ ] LinkedIn / GitBook content notes (optional; Phase 7 site is the primary shareable deck)

Deliverable: Repo is demo-ready; diagram, code-flow doc, and runbook accurate ✓

---

### Phase 7 — Project presentation site (Vercel)
**Goal:** Standalone **React + Vite + Tailwind** app in `presentation/` that documents objectives, code flow, stack, and **Mermaid** (flow + sequence + any useful extras) for deployment on **Vercel**. Static explainer only — **not** the Phase 5 product frontend.

**Spec pointer:** [`docs/presentation_site.md`](presentation_site.md)

Tasks:
- [ ] 7.1 — Scaffold `presentation/` (React, Vite, TypeScript, Tailwind)
- [ ] 7.2 — Content: objectives, learning outcomes, core formula (base + spread), LLM vs deterministic boundaries
- [ ] 7.3 — Code flow: reuse or link **`docs/code_flow.md`**; add any stakeholder-friendly copy; repo map, agents / tools / MCP / FastAPI / ADK entry (`backend/agent.py`)
- [ ] 7.4 — Mermaid: architecture or context flowchart + sequence diagram (pricing request through pipeline)
- [ ] 7.5 — Extra artifacts: stack table, session/context summary, LiteLLM proxy path; links to key `docs/*.md`
- [ ] 7.6 — Vercel: document root `presentation`, build/output; add `presentation/README.md` with deploy steps
- [ ] 7.7 — Smoke: production build, diagrams render, deployed URL loads ✓

Deliverable: Shareable Vercel URL with accurate project story and diagrams ✓

---

### Phase 8 — Guardrails with Edictum (Post-MVP)
**Goal:** Enforce deterministic tool-call contracts outside the model.

> Full implementation is out of MVP scope.
> Four contracts are pre-defined in `docs/guardrails_edictum.md`.
> Add this phase before any demo with real or realistic customer data.

Tasks:
- [ ] 8.1 — `pip install edictum`, create `contracts/pricing_agent.yaml`
- [ ] 8.2 — Contract 1: customer data scope (agent fetches only requested customer)
- [ ] 8.3 — Contract 2: audit log integrity (final_rate cannot be modified before logging)
- [ ] 8.4 — Contract 3: session call cap (runaway loop protection, max 20 calls)
- [ ] 8.5 — Contract 4: policy file read-only (filesystem MCP cannot write)
- [ ] 8.6 — Run in **observe mode** first — review `CALL_WOULD_DENY` logs before enforcing
- [ ] 8.7 — Switch to **enforce mode** — verify all 5 personas still price correctly

Deliverable: Edictum contracts enforced (or observed) without breaking seeded personas ✓

---

## Pricing Policy Config Format

`config/pricing_policy_TD_1Y.json`

```json
{
  "product": "TD_1Y",
  "tenor_months": 12,
  "base_rate": 4.25,
  "score_tiers": [
    { "min": 0,  "max": 19,  "tier": "STANDARD",  "spread": 0.00 },
    { "min": 20, "max": 39,  "tier": "SILVER",     "spread": 0.03 },
    { "min": 40, "max": 59,  "tier": "GOLD",       "spread": 0.06 },
    { "min": 60, "max": 79,  "tier": "PLATINUM",   "spread": 0.10 },
    { "min": 80, "max": 100, "tier": "ELITE",      "spread": 0.15 }
  ],
  "caps": {
    "max_spread": 0.20,
    "segment_caps": {
      "STANDARD": 0.05,
      "PREMIUM": 0.20
    },
    "product_cap": 0.15
  },
  "signal_weights": {
    "avg_monthly_balance_gte_100k": 30,
    "has_investment_product": 20,
    "product_holding_count_gte_3": 15,
    "intl_remittance_count_gte_2": 10,
    "salary_credit_count_gte_3": 10,
    "local_transfer_count_gte_10": 5,
    "tenure_months_gt_24": 5,
    "segment_premium": 5
  },
  "stale_signal_threshold_days": 90
}
```

---

## Customer Personas for Seeding

| ID | Name | Segment | Expected Tier | Key Signals |
|---|---|---|---|---|
| C001 | New customer | STANDARD | STANDARD (INSUFFICIENT_HISTORY) | tenure = 1 month |
| C002 | Basic saver | STANDARD | SILVER | balance 50K, 2 products |
| C003 | Active transactor | STANDARD | GOLD | balance 80K, transfers, remittances |
| C004 | High value | PREMIUM | PLATINUM | balance 150K, investment, 4 products |
| C005 | Elite relationship | PREMIUM | ELITE | balance 250K, all signals active |

---

## Key Design Rules (enforce in code review)

1. **Compliance Agent always runs** — never skipped, never optional
2. **Pricing Calculator is deterministic** — no LLM, no randomness, fully testable
3. **Agents orchestrate, tools calculate** — agents never do math inline
4. **All signals have defaults** — no signal absence should cause an error
5. **Every pricing decision is logged** — pricing_audit is immutable append-only
6. **No raw SQL exposed** — all DB access via MCP tools or query functions
7. **Reason codes always present** — even for zero-spread results
8. **LLM traffic uses LiteLLM** (Phase 4+) — centralize provider keys on the proxy; app uses `LITELLM_BASE_URL` + proxy key + `LLM_MODEL` (see Phase 3A)
9. **Guardrails are not optional at production** — system prompt instructions are not enforcement; see `docs/guardrails_edictum.md` (**Phase 8**)
10. **Presentation site is docs-only** — `presentation/` (Phase 7) must not become the product API surface; product UI stays in `frontend/` (Phase 5)
11. **`docs/code_flow.md` stays true to the code** — any change to the pricing pipeline’s execution shape must update that doc (tables + Mermaid) in the same change; see Phase 6 note and [`docs/code_flow.md`](code_flow.md)
