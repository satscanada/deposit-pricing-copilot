# Code flow — Deposit Pricing Copilot

> **Audience:** Developers who want to **read the codebase** in execution order, not business stakeholders.
> **Companion:** [`session_context_architecture.md`](session_context_architecture.md) (why `PricingContext` and session state exist).

## When to update this document (required)

This file is **maintained alongside code**, not written once. In the **same PR or Cursor session** as the code change, edit `docs/code_flow.md` when you touch any of:

- `backend/agent.py`, orchestration, or agent **call order**
- Any `backend/app/agents/*` agent, logic, or tools
- `backend/app/models/pricing_context.py` (fields or semantics)
- `backend/app/main.py` or other **pricing-related HTTP** entrypoints
- `backend/app/tools/pricing_calculator.py` **public surface** or deterministic pipeline steps
- `backend/app/db/queries.py` or in-path **MCP** usage that affects how pricing data is loaded or logged

Update the **“What runs today vs planned”** table, **repo map**, **module table**, and **Mermaid** diagrams if the change would confuse a reader who only had the old doc.

**Tracked as:** Phase 6 task **6.5** (initial) + standing rule in `STATUS.md` Phase 6, `docs/DEVELOPMENT_PLAN.md` Phase 6, and `.cursor/rules/general.mdc`.

---

## 1. What runs today vs planned

| Layer | Path | Status |
|-------|------|--------|
| HTTP API | `backend/app/main.py` | **Live:** `GET /health` only |
| Pricing recommend API | `POST /api/v1/pricing/recommend` | **Planned** (Phase 4.8): will invoke ADK / orchestrator |
| ADK root agent | `backend/agent.py` → `root_agent` | **Planned** (Phase 4.6): composes sub-agents + `LiteLlm` |
| Sub-agents | `backend/app/agents/*_agent.py` | **Live:** each agent is testable; wired by orchestrator when 4.6 lands |
| Deterministic pricing | `backend/app/tools/pricing_calculator.py` | **Live:** pure functions |
| DB access | `backend/app/db/queries.py` + `pool.py` | **Live:** asyncpg; only SQL location |
| MCP (stdio servers) | `backend/app/mcp/postgres_mcp.py`, `filesystem_mcp.py` | **Live:** for MCP clients; **in-process agents call the same logic** via `queries` / `policy_files` |

The **sequence diagrams below** show the **intended end-to-end pricing request** once the orchestrator and API exist. Until then, **pytest** drives each agent with a seeded `PricingContext` in session state (see `backend/tests/test_*_agent.py`).

---

## 2. Repository map (backend, code-first)

```
backend/
├── agent.py                    # ADK entry: root_agent (Phase 4.6)
├── app/
│   ├── main.py                 # FastAPI app
│   ├── core/settings.py        # env: DATABASE_URL, LITELLM_*, LLM_MODEL, …
│   ├── models/
│   │   ├── pricing_context.py  # PricingContext + PRICING_CONTEXT_STATE_KEY
│   │   ├── customer.py         # Customer, CustomerSignals
│   │   ├── policy.py           # PricingPolicy
│   │   └── pricing.py          # PricingRequest / PricingResponse (API shapes)
│   ├── db/
│   │   ├── pool.py             # asyncpg pool for agents/tests
│   │   └── queries.py          # get_customer_signals_bundle, log_pricing_audit, …
│   ├── tools/
│   │   └── pricing_calculator.py  # handle_defaults, score, tier, pre-compliance bundle
│   ├── mcp/
│   │   ├── postgres_mcp.py     # MCP tools → queries
│   │   ├── filesystem_mcp.py   # MCP tools → policy JSON
│   │   └── policy_files.py     # load_pricing_policy_file (shared with PolicyAgent path)
│   └── agents/
│       ├── customer_insight_agent.py   + customer_insight_logic.py + customer_insight_tools.py
│       ├── policy_agent.py             + policy_agent_logic.py + policy_agent_tools.py
│       ├── pricing_decision_agent.py   + pricing_decision_logic.py + pricing_decision_tools.py
│       ├── compliance_agent.py         + compliance_agent_logic.py + compliance_agent_tools.py
│       └── explainability_agent.py     + explainability_* (LiteLLM acompletion)
└── tests/                      # One file per agent / tool / MCP
```

**Naming pattern:** `*_agent.py` = ADK `BaseAgent` subclass; `*_logic.py` = deterministic merge into `PricingContext`; `*_tools.py` = `FunctionTool` wrappers where used.

---

## 3. Intra-request state: `PricingContext`

All sub-agents read and write the same object, stored in ADK **`session.state["pricing_context"]`** (see `PRICING_CONTEXT_STATE_KEY`).

Rough write order:

1. **Request start** (orchestrator / API): create `PricingContext` with `request_id`, `customer_id`, `product`, `deposit_amount`, `tenor_months`.
2. **CustomerInsightAgent** → `customer`, `signals`, `stale_flags`, `insight_error_code`, `trace[]`.
3. **PolicyAgent** → `policy`, `base_rate`, `policy_error_code`, `trace[]`.
4. **PricingDecisionAgent** → `relationship_score`, `spread_tier`, `personalized_spread`, `reason_codes`, `score_breakdown`, `trace[]`.
5. **ComplianceAgent** → `caps_applied`, `final_rate`, `compliance_error_code`, `trace[]` (may adjust spread / rate).
6. **ExplainabilityAgent** → `explanation`, `next_best_action`, `explainability_error_code`, `trace[]` (LLM from summary, not raw DB rows).

Source of truth for fields: `backend/app/models/pricing_context.py`.

---

## 4. Module responsibilities (quick lookup)

| Module | Responsibility |
|--------|----------------|
| `pricing_calculator.py` | Stale/missing defaults, weighted score, tier spread, cap math — **no I/O** |
| `queries.py` | All SQL: customers + signals + `pricing_audit` |
| `policy_files.py` | Read `pricing_policy_TD_1Y.json` from disk using settings |
| `customer_insight_logic.py` | Call `get_customer_signals_bundle`, merge into context, staleness |
| `policy_agent_logic.py` | Call `load_pricing_policy_file`, merge into context |
| `pricing_decision_logic.py` | Call calculator; merge pre-compliance pricing |
| `compliance_agent_logic.py` | Apply caps to spread/rate; merge compliance result |
| `explainability_summary.py` | Build **small** structured summary for LLM |
| `explainability_agent_logic.py` | `litellm.acompletion` via LiteLLM OpenAI-compatible API |

---

## 5. Mermaid — package dependency flow (read order)

Shows **who imports whom** for a single pricing request (simplified; tests may import subsets).

```mermaid
flowchart TB
  subgraph entry [Entry - planned]
    API[FastAPI POST recommend]
    ROOT[agent.py root_agent]
  end

  subgraph agents [app.agents]
    CI[CustomerInsightAgent]
    PA[PolicyAgent]
    PD[PricingDecisionAgent]
    CA[ComplianceAgent]
    EX[ExplainabilityAgent]
  end

  subgraph data [Data and tools]
    PC[PricingContext]
    Q[db.queries]
    POOL[db.pool]
    PF[mcp.policy_files]
    CALC[tools.pricing_calculator]
    LLM[litellm / LiteLLM]
  end

  API --> ROOT
  ROOT --> CI
  ROOT --> PA
  ROOT --> PD
  ROOT --> CA
  ROOT --> EX

  CI --> PC
  CI --> POOL
  POOL --> Q

  PA --> PC
  PA --> PF

  PD --> PC
  PD --> CALC

  CA --> PC
  CA --> CALC

  EX --> PC
  EX --> LLM
```

---

## 6. Mermaid — sequence: one pricing recommendation (target runtime)

Assumes **Phase 4.6–4.8** complete: client → API → orchestrator → agents. **LiteLLM** must be up for the explainability step.

```mermaid
sequenceDiagram
  autonumber
  participant Client
  participant API as FastAPI
  participant OR as root_agent
  participant CI as CustomerInsightAgent
  participant DB as PostgreSQL
  participant PA as PolicyAgent
  participant FS as Policy JSON
  participant PD as PricingDecisionAgent
  participant CALC as pricing_calculator
  participant CA as ComplianceAgent
  participant EX as ExplainabilityAgent
  participant LLM as LiteLLM

  Client->>API: POST /api/v1/pricing/recommend
  API->>OR: run with session.state pricing_context

  OR->>CI: _run_async_impl
  CI->>DB: get_customer_signals_bundle (via pool / queries)
  DB-->>CI: customer + signals
  CI-->>OR: update session.state PricingContext

  OR->>PA: _run_async_impl
  PA->>FS: load_pricing_policy_file
  FS-->>PA: PricingPolicy JSON
  PA-->>OR: update PricingContext policy + base_rate

  OR->>PD: _run_async_impl
  PD->>CALC: handle_defaults + score + tier + pre-compliance
  CALC-->>PD: PreCompliancePricing
  PD-->>OR: update score, tier, spread, reason_codes

  OR->>CA: _run_async_impl
  CA->>CALC: apply_caps (deterministic)
  CALC-->>CA: capped spread / final_rate fields
  CA-->>OR: update final_rate, caps_applied

  OR->>EX: _run_async_impl
  EX->>LLM: acompletion (summary only)
  LLM-->>EX: explanation + NBA text
  EX-->>OR: update explanation fields

  OR-->>API: final PricingContext / response shape
  API-->>Client: JSON + trace
```

**Note:** `log_pricing_decision` / `pricing_audit` persistence may run in the orchestrator or a dedicated audit step — follow the implementation in `STATUS.md` task 4.8+ when merged.

---

## 7. How to trace execution in tests (today)

Without the full API:

1. Open `backend/tests/test_customer_insight.py`, `test_policy_agent.py`, `test_pricing_decision_agent.py`, `test_compliance_agent.py`, `test_explainability_agent.py`.
2. Each file builds or mocks `PricingContext`, sets `session.state[PRICING_CONTEXT_STATE_KEY]`, and runs one agent’s `_run_async_impl` (or logic helpers).
3. Run: `cd backend && uv run pytest tests/test_*_agent.py -v`

This is the **same logical order** as the sequence diagram, without HTTP and without `root_agent` composition until Phase 4.6.

---

## 8. Related documents

| Doc | Use when |
|-----|----------|
| [`use_case_a_v2.md`](use_case_a_v2.md) | Business rules, reason codes, API JSON shape |
| [`session_context_architecture.md`](session_context_architecture.md) | Session vs audit vs LLM token budget |
| [`DEVELOPMENT_PLAN.md`](DEVELOPMENT_PLAN.md) | Phase tasks and deliverables |
| [`guardrails_edictum.md`](guardrails_edictum.md) | Phase 8 tool-call contracts (not in MVP code path) |
