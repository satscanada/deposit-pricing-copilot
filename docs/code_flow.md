# Code flow — Deposit Pricing Copilot

> **Audience:** Developers who want to **read the codebase** in execution order, not business stakeholders.
> **Narrative walkthrough (UI → C005 recommendation):** [`codeflow.md`](codeflow.md).
> **Companion:** [`session_context_architecture.md`](session_context_architecture.md) (why `PricingContext` and session state exist).

## When to update this document (required)

This file is **maintained alongside code**, not written once. In the **same PR or Cursor session** as the code change, edit `docs/code_flow.md` when you touch any of:

- `backend/agent.py`, `backend/adk_agents/**/agent.py`, orchestration, or **call order**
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
| Product UI | `frontend/` (Vite + shadcn; static build + nginx in Docker) | **Live:** `POST /api/v1/pricing/recommend` via same-origin `/api` (Vite dev proxy or nginx → `api:8000`) |
| HTTP API | `backend/app/main.py` | **Live:** `GET /health` + `POST /api/v1/pricing/recommend` |
| Pricing recommend API | `app/api/v1/pricing.py` → `app/services/pricing_adk_runner.py` | **Live:** `POST …/recommend`; same ordered steps as `SequentialAgent` `pricing_pipeline` (logic helpers); see HTTP contract + ADK session note below |
| ADK root agent | `adk_agents/deposit_pricing/agent.py` → lazy `root_agent`; shim `backend/agent.py` | **Live:** `Agent` (`LiteLlm`) + `SequentialAgent` `pricing_pipeline` |
| Sub-agents | `backend/app/agents/*_agent.py` | **Live:** composed in order inside `build_pricing_pipeline()` |
| Deterministic pricing | `backend/app/tools/pricing_calculator.py` | **Live:** pure functions |
| DB access | `backend/app/db/queries.py` + `pool.py` | **Live:** asyncpg; only SQL location |
| MCP (stdio servers) | `backend/app/mcp/postgres_mcp.py`, `filesystem_mcp.py` | **Live:** for MCP clients; **in-process agents call the same logic** via `queries` / `policy_files` |

**HTTP contract (`POST /api/v1/pricing/recommend`):**

- **200:** `PricingRecommendResponse` — pricing fields, `request_id`, `trace`, `next_best_action`. On success, **`log_audit_from_context`** appends **`pricing_audit`**; if the audit insert raises, the error is logged and the **200 response is still returned**.
- **400:** `{ "error": "…", "code": "CUSTOMER_NOT_FOUND" }` or `{ …, "code": "POLICY_NOT_FOUND" }`.
- **500:** `{ "error": "…", "code": "PRICING_PIPELINE_FAILED", "trace": … }` when `final_rate` is missing after the pipeline.

**ADK `Runner` + `InMemorySessionService` note:** `BaseAgent` implementations update `ctx.session.state` in memory, but the in-memory session service **persists** state deltas from **events** (`event.actions.state_delta`). In-place mutations alone are **not** written back to the stored session, so `get_session()` after a `Runner` invocation can still show the **initial** `pricing_context`. The **FastAPI** path therefore calls the same logic the agents use (`run_customer_insight` → `run_policy_load` → `run_pricing_decision` → `run_compliance` → `run_explainability`) in `pricing_adk_runner.py`. **`adk web`** still uses `root_agent` + `SequentialAgent` for interactive orchestration.

**LiteLLM / OpenAI-compatible:** `explainability_agent_logic` and ADK `LiteLlm` use **`custom_llm_provider="openai"`** when `LITELLM_BASE_URL` is set so calls hit `/v1/chat/completions` on the proxy (not provider-native `generateContent`). **`LLM_MODEL`** must match an id from the proxy’s model list (`GET <base>/models`); see `app/core/settings.py` for versioned `gemini-*.*` normalization.

The **sequence diagram** below matches that runtime order (orchestrator omitted for the HTTP path).

**Browser → API paths:**

- **Local dev:** `cd frontend && npm run dev` — Vite proxies `/api` to `127.0.0.1:8000` (`vite.config.ts`).
- **Docker demo:** `docker compose --profile demo` — nginx in the `frontend` service proxies `/api` to the `api` service (`frontend/nginx.conf`). Run **`./scripts/docker_up.sh`** from the repo root (migrate + seed + up; loads **`.env`** via `docker compose --env-file`).

---

## 2. Repository map (backend, code-first)

```
backend/
├── agent.py                    # Shim → adk_agents.deposit_pricing.agent.root_agent
├── adk_agents/
│   └── deposit_pricing/
│       └── agent.py            # root_agent: LiteLlm orchestrator + SequentialAgent pipeline
├── app/
│   ├── main.py                 # FastAPI app + routers
│   ├── api/v1/pricing.py       # POST /api/v1/pricing/recommend
│   ├── services/
│   │   └── pricing_adk_runner.py  # Ordered pipeline (same steps as ADK pricing_pipeline)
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

**Frontend (product UI, Phase 5):**

```
frontend/
├── src/
│   ├── App.tsx                 # PricingInput / Output / TracePanel + API hook
│   ├── api/recommend.ts        # postPricingRecommend → POST /api/v1/pricing/recommend
│   ├── components/
│   │   ├── PricingInput.tsx
│   │   ├── PricingOutput.tsx
│   │   ├── TracePanel.tsx
│   │   └── ui/                 # shadcn primitives
│   └── types/pricing.ts        # Payload + response types; DEMO_C005_ELITE_PAYLOAD
├── Dockerfile                  # npm build → nginx (proxies /api → api:8000)
└── nginx.conf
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
| `explainability_agent_logic.py` | `litellm.acompletion` → LiteLLM OpenAI-compatible API; `custom_llm_provider="openai"` when proxy base URL is set |
| `app/core/settings.py` | Env loading; optional normalization of versioned bare `gemini-M.N-*` → `gemini/…` for LiteLLM routes |

---

## 5. Mermaid — package dependency flow (read order)

Shows **who imports whom** for a single pricing request (simplified; tests may import subsets).

```mermaid
flowchart TB
  subgraph entry [Entry]
    API[FastAPI POST recommend]
    RUN[pricing_adk_runner.run_pricing_adk]
    ROOT[adk web: pricing_orchestrator + LiteLlm]
    SEQ[SequentialAgent pricing_pipeline]
  end

  subgraph agents [app.agents logic / ADK agents]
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

  API --> RUN
  RUN --> CI
  RUN --> PA
  RUN --> PD
  RUN --> CA
  RUN --> EX

  ROOT --> SEQ
  SEQ --> CI
  SEQ --> PA
  SEQ --> PD
  SEQ --> CA
  SEQ --> EX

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

## 6. Mermaid — sequence: one pricing recommendation (HTTP path)

**LiteLLM** must be reachable for a successful explainability LLM call (otherwise `explainability_agent_logic` returns a fallback message). On success, the API also appends **`pricing_audit`** via `log_pricing_audit`.

```mermaid
sequenceDiagram
  autonumber
  participant Client
  participant API as FastAPI
  participant RUN as run_pricing_adk
  participant CI as customer_insight_logic
  participant DB as PostgreSQL
  participant PA as policy_agent_logic
  participant FS as Policy JSON
  participant PD as pricing_decision_logic
  participant CALC as pricing_calculator
  participant CA as compliance_agent_logic
  participant EX as explainability_agent_logic
  participant LLM as LiteLLM
  participant AUD as log_pricing_audit

  Client->>API: POST /api/v1/pricing/recommend
  API->>RUN: async pipeline
  RUN->>CI: run_customer_insight
  CI->>DB: get_customer_signals_bundle (via pool / queries)
  DB-->>CI: customer + signals
  CI-->>RUN: PricingContext

  RUN->>PA: run_policy_load
  PA->>FS: load_pricing_policy_file
  FS-->>PA: PricingPolicy JSON
  PA-->>RUN: PricingContext

  RUN->>PD: run_pricing_decision
  PD->>CALC: handle_defaults + score + tier + pre-compliance
  CALC-->>PD: PreCompliancePricing
  PD-->>RUN: PricingContext

  RUN->>CA: run_compliance
  CA->>CALC: apply_caps (deterministic)
  CALC-->>CA: capped spread / final_rate fields
  CA-->>RUN: PricingContext

  RUN->>EX: run_explainability
  EX->>LLM: acompletion (summary only)
  LLM-->>EX: explanation + NBA text
  EX-->>RUN: PricingContext

  API->>AUD: log_pricing_audit (on success)
  API-->>Client: JSON + trace
```

**`adk web` path:** `pricing_orchestrator` (LiteLLM) hands off to the same `SequentialAgent` sub-agents; order matches the diagram above.

---

## 7. How to trace execution in tests (today)

1. **HTTP:** `backend/tests/test_pricing_recommend_api.py` (mocked pipeline + optional `RUN_PRICING_E2E=1` live call).
2. **Per-agent:** `backend/tests/test_customer_insight.py`, `test_policy_agent.py`, `test_pricing_decision_agent.py`, `test_compliance_agent.py`, `test_explainability_agent.py` — `PricingContext` + logic or `_run_async_impl`.
3. **Compliance mapping:** `backend/tests/test_compliance_caps_mapping.py` (`caps_trace_labels_to_flags` / API cap dict shape).
4. **ADK root:** `backend/tests/test_root_agent.py` (pipeline wiring / lazy `root_agent` import surface).
5. **Personas + LiteLLM:** `scripts/pricing_personas_smoke.py` (C001–C005 tier + non-empty explanation or fallback text).

Run: `cd backend && uv run pytest tests/ -v`

---

## 8. Related documents

| Doc | Use when |
|-----|----------|
| [`use_case_a_v2.md`](use_case_a_v2.md) | Business rules, reason codes, API JSON shape |
| [`session_context_architecture.md`](session_context_architecture.md) | Session vs audit vs LLM token budget |
| [`DEVELOPMENT_PLAN.md`](DEVELOPMENT_PLAN.md) | Phase tasks and deliverables |
| [`guardrails_edictum.md`](guardrails_edictum.md) | Phase 8 tool-call contracts (not in MVP code path) |
