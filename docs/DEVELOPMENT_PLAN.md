# Development Plan — Retail Deposit Pricing Copilot

## Project Overview

**Goal:** Learning project to understand AI agent orchestration, MCP tool patterns,
and deterministic pricing logic in a retail banking context.

**Stack:**
- Backend: Python 3.12+, FastAPI, Pydantic v2
- Database: PostgreSQL 16 (pgvector-ready)
- Agent Framework: Google ADK (adk run / adk web)
- LLM: [GEMINI_MODEL] via Google AI Studio API key
  → Model TBD — candidates: gemini-2.0-flash (fast/cheap), gemini-2.5-pro (most capable)
  → Set GEMINI_MODEL in .env before Phase 4. Update this line when decided.
- LLM SDK: google-genai Python SDK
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
│   ├── use_case_a_v2.md        ← Use case spec (source of truth)
│   ├── DEVELOPMENT_PLAN.md     ← This file
│   ├── CLAUDE.md               ← Claude Code context
│   └── architecture.md
├── backend/
│   ├── agent.py                    ← ADK entry point (exposes root_agent)
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── pricing.py
│   │   ├── agents/
│   │   │   ├── orchestrator.py
│   │   │   ├── customer_insight.py
│   │   │   ├── policy.py
│   │   │   ├── pricing_decision.py
│   │   │   ├── compliance.py
│   │   │   └── explainability.py
│   │   ├── tools/
│   │   │   ├── pricing_calculator.py   ← deterministic, no LLM
│   │   │   └── mock_data_generator.py
│   │   ├── mcp/
│   │   │   ├── postgres_mcp.py
│   │   │   └── filesystem_mcp.py
│   │   ├── models/
│   │   │   ├── customer.py
│   │   │   ├── pricing.py
│   │   │   └── policy.py
│   │   └── db/
│   │       ├── connection.py
│   │       └── queries.py
│   ├── config/
│   │   └── pricing_policy_TD_1Y.json
│   ├── tests/
│   │   ├── test_pricing_calculator.py
│   │   ├── test_compliance.py
│   │   └── test_agents.py
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── PricingInput.tsx
│   │   │   ├── PricingOutput.tsx
│   │   │   └── TracePanel.tsx
│   │   └── App.tsx
│   └── package.json
├── scripts/
│   └── seed_db.py
├── docker-compose.yml
└── .env.example
```

---

## Phase Breakdown

### Phase 1 — Foundation (Week 1)
**Goal:** PostgreSQL running, schema seeded, policy config file in place.

Tasks:
- [ ] Set up uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest)
- [ ] Docker Compose with PostgreSQL 16
- [ ] Create DB schema (customers, customer_signals, pricing_audit)
- [ ] Seed 5 customer personas (low/mid/high value + edge cases)
- [ ] Create pricing_policy_TD_1Y.json
- [ ] Write Pydantic models for Customer, PricingRequest, PricingResponse
- [ ] Basic FastAPI app with health endpoint

Deliverable: `docker compose up` → DB seeded → `GET /health` returns 200

---

### Phase 2 — Pricing Calculator Tool (Week 1–2)
**Goal:** Deterministic pricing tool, fully tested, no LLM dependency.

Tasks:
- [ ] Implement `calculate_score()` — evaluate signals against weight conditions
- [ ] Implement `map_score_to_tier()` — score band → tier → spread
- [ ] Implement `apply_caps()` — max_spread, segment_cap, product_cap
- [ ] Implement `handle_defaults()` — stale/missing signal logic
- [ ] Generate reason_codes from active signals
- [ ] Unit tests: 10+ cases covering all tiers, edge cases, caps, staleness

Deliverable: `pytest tests/test_pricing_calculator.py` → all green

---

### Phase 3 — MCP Servers (Week 2)
**Goal:** Two working MCP servers — PostgreSQL and filesystem.

Tasks:
- [ ] PostgreSQL MCP: `get_customer_signals(customer_id)` tool
- [ ] PostgreSQL MCP: `log_pricing_decision(...)` tool
- [ ] Filesystem MCP: `get_pricing_policy(product, tenor)` tool
- [ ] Test both MCP servers standalone

Deliverable: MCP tools callable independently, returning correct data

---

### Phase 4 — Agent Orchestration (Week 2–3)
**Goal:** Full agent chain working end-to-end via API.

Tasks:
- [ ] Orchestrator Agent — routes request, coordinates flow, handles errors
- [ ] Customer Insight Agent — calls PostgreSQL MCP, validates freshness
- [ ] Policy Agent — calls filesystem MCP
- [ ] Pricing Decision Agent — calls Pricing Calculator Tool, applies defaults
- [ ] Compliance Agent — applies caps (always runs)
- [ ] Explainability Agent — generates explanation + NBA
- [ ] Wire all agents in orchestrator
- [ ] FastAPI endpoint: `POST /api/v1/pricing/recommend`
- [ ] Return structured PricingResponse including trace

Deliverable: `curl POST /api/v1/pricing/recommend` → full JSON response with trace

---

### Phase 5 — Frontend (Week 3)
**Goal:** Working UI with input, output, and trace panels.

Tasks:
- [ ] React + Vite + shadcn/ui setup
- [ ] PricingInput component (customer, product, amount, tenor)
- [ ] PricingOutput component (rate, tier badge, score breakdown, explanation)
- [ ] TracePanel component (agent steps, MCP calls, timing)
- [ ] Connect to backend API
- [ ] Handle loading / error states

Deliverable: UI end-to-end demo with trace visible

---

### Phase 6 — Polish and Learning Review (Week 4)
**Goal:** Clean code, documented learnings, demo-ready.

Tasks:
- [ ] Audit log verified (pricing_audit table populated)
- [ ] All edge cases handled (INSUFFICIENT_HISTORY, STALE_DATA, etc.)
- [ ] README with setup instructions
- [ ] Architecture diagram
- [ ] LinkedIn / GitBook content notes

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
8. **Guardrails are not optional at production** — system prompt instructions are not enforcement; see `docs/guardrails_edictum.md`

---

## Phase 7 — Guardrails with Edictum (Post-MVP)

> Full implementation is out of MVP scope.
> Four contracts are pre-defined in `docs/guardrails_edictum.md`.
> Add this phase before any demo with real or realistic customer data.

- [ ] 7.1 — `pip install edictum`, create `contracts/pricing_agent.yaml`
- [ ] 7.2 — Contract 1: customer data scope (agent fetches only requested customer)
- [ ] 7.3 — Contract 2: audit log integrity (final_rate cannot be modified before logging)
- [ ] 7.4 — Contract 3: session call cap (runaway loop protection, max 20 calls)
- [ ] 7.5 — Contract 4: policy file read-only (filesystem MCP cannot write)
- [ ] 7.6 — Run in **observe mode** first — review `CALL_WOULD_DENY` logs before enforcing
- [ ] 7.7 — Switch to **enforce mode** — verify all 5 personas still price correctly
