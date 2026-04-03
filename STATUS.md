# STATUS.md — Deposit Pricing Copilot

> Single source of truth for dev progress across Cursor, VSCode, and Claude Code sessions.
> Update this file at the end of every task. Never let it go stale.
> When **every task in a phase** is complete, also update **CURSOR_START.md** so the next phase’s
> composer prompt is marked current — see **## After each phase ends** in `CURSOR_START.md`.

## Current Phase
Phase 6 — Polish

## Active Task
🔄 Task 6.1 — Edge case audit (all reason codes exercised)

## Last Updated
2026-03-28 [TOOL USED: Cursor] — **`scripts/docker_stop.sh`**, **`scripts/docker_cleanup.sh`** (teardown + `down`, optional `-v`); **`db_teardown.sh`** uses `--env-file .env` when present; **`docs/quickstart.md`** (run / stop / clean); README + `PROJECT_GUIDE` links.

---

## Phase 1 — Foundation

- [x] 1.1 — uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest) ✅ 2026-03-24 09:24 MDT
- [x] 1.2 — docker-compose.yml (pgvector/pgvector:pg16, env vars, volume mount) ✅ 2026-03-24 09:34 MDT
- [x] 1.3 — `.env.example` + settings.py (pydantic-settings, DATABASE_URL, Google AI env) ✅ 2026-03-24 11:11 MDT
- [x] 1.4 — DB schema SQL (customers, customer_signals, pricing_audit tables) ✅ 2026-03-24 11:14 MDT
- [x] 1.5 — scripts/seed_db.py (5 customer personas: C001–C005) ✅ 2026-03-24 11:22 MDT
- [x] 1.6 — pricing_policy_TD_1Y.json (base_rate, score_tiers, caps, signal_weights) ✅ 2026-03-24 11:38 MDT
- [x] 1.7 — Pydantic models (CustomerSignals, PricingRequest, PricingResponse, PricingPolicy) ✅ 2026-03-24 11:38 MDT
- [x] 1.8 — FastAPI app skeleton + GET /health endpoint ✅ 2026-03-24 11:38 MDT
- [x] 1.9 — Phase 1 smoke test: docker compose up → seed → GET /health → 200 ✓ ✅ 2026-03-24 11:38 MDT

## Phase 2 — Pricing Calculator Tool ✅ COMPLETE (2026-03-24)

- [x] 2.1 — handle_defaults() — stale/missing signal logic + reason codes ✅ 2026-03-24
- [x] 2.2 — calculate_score() — signal evaluation + weighted sum ✅ 2026-03-24
- [x] 2.3 — map_score_to_tier() — score band → tier → spread ✅ 2026-03-24
- [x] 2.4 — apply_caps() — max_spread, segment_cap, product_cap ✅ 2026-03-24
- [x] 2.5 — Unit tests: all 5 tiers (boundary values) ✅ 2026-03-24
- [x] 2.6 — Unit tests: all caps (max_spread, segment, product) ✅ 2026-03-24
- [x] 2.7 — Unit tests: stale signals, missing signals, INSUFFICIENT_HISTORY ✅ 2026-03-24
- [x] 2.8 — pytest all green ✓ ✅ 2026-03-24

## Phase 3 — MCP Servers ✅ COMPLETE (2026-03-24)

- [x] 3.1 — postgres_mcp.py: get_customer_signals(customer_id) ✅ 2026-03-24
- [x] 3.2 — postgres_mcp.py: log_pricing_decision(audit_record) ✅ 2026-03-24
- [x] 3.3 — filesystem_mcp.py: get_pricing_policy(product, tenor_months) ✅ 2026-03-24
- [x] 3.4 — tests/test_mcp_tools.py + scripts/run_mcp_postgres.sh, run_mcp_filesystem.sh ✅ 2026-03-24

## Phase 3A — LiteLLM gateway ✅ COMPLETE (2026-03-24)

- [x] 3A.1 — LiteLLM running (Compose or CLI); Google AI Studio key only on LiteLLM config ✅ 2026-03-24
- [x] 3A.2 — `.env.example` + settings: `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LLM_MODEL` ✅ 2026-03-24
- [x] 3A.3 — Smoke test: OpenAI-compatible call through LiteLLM → Gemini (`scripts/litellm_smoke.sh`) ✅ 2026-03-24
- [x] 3A.4 — README/docs: start order, how to swap `LLM_MODEL` without app Google key ✅ 2026-03-24

## Phase 4 — Agent Orchestration (LLM via LiteLLM) ✅ COMPLETE (2026-03-28)

- [x] 4.0 — Read docs/session_context_architecture.md (pre-req before any agent code) ✅ 2026-03-24
- [x] 4.1 — customer_insight_agent (ADK Agent, get_customer_signals tool, freshness check) ✅ 2026-03-24
- [x] 4.2 — policy_agent (ADK Agent, get_pricing_policy tool) ✅ 2026-03-24
- [x] 4.3 — pricing_decision_agent (ADK Agent, pricing_calculator tool, applies defaults) ✅ 2026-03-24
- [x] 4.4 — compliance_agent (ADK Agent, apply_caps tool — always runs) ✅ 2026-03-24
- [x] 4.5 — explainability_agent (ADK Agent, LLM **via LiteLLM** — explanation + NBA) ✅ 2026-03-24
- [x] 4.6 — root_agent: `adk_agents/deposit_pricing/agent.py` + shim `backend/agent.py` (`LiteLlm` → `LITELLM_*` + `LLM_MODEL`; `SequentialAgent` `pricing_pipeline`) ✅ 2026-03-24
- [x] 4.7 — Persona smoke (**LiteLLM up**): `scripts/pricing_personas_smoke.py` C001–C005 tier + explanation (fallback if LLM misconfigured) ✅ 2026-03-28
- [x] 4.8 — FastAPI `POST /api/v1/pricing/recommend` + `PricingRecommendResponse` (trace, NBA) ✅ 2026-03-28
- [x] 4.9 — `scripts/pricing_recommend_smoke.sh` + pytest (`test_pricing_recommend_api.py`; opt-in `RUN_PRICING_E2E=1`) ✅ 2026-03-28

## Phase 5 — Frontend ✅ COMPLETE (2026-03-28)

> API-only to browser; LLM remains backend → LiteLLM (same as Phase 4).

- [x] 5.1 — React + Vite + shadcn/ui scaffold ✅ 2026-03-28
- [x] 5.2 — PricingInput component ✅ 2026-03-28
- [x] 5.3 — PricingOutput component (rate, tier badge, score breakdown) ✅ 2026-03-28
- [x] 5.4 — TracePanel component ✅ 2026-03-28
- [x] 5.5 — Connect to backend API ✅ 2026-03-28
- [x] 5.6 — End-to-end UI demo: C005 → ELITE tier + Docker Compose `demo` ✓ ✅ 2026-03-28

## Phase 6 — Polish

> **`docs/code_flow.md` upkeep (ongoing, not a one-off):** Whenever a task changes **agent wiring**, **`backend/adk_agents/**/agent.py`**, **`PricingContext`**, **pricing HTTP routes**, **calculator I/O boundaries**, **DB/MCP surfaces** used by the pipeline, or **meaningful module layout** under `backend/app/` — update **`docs/code_flow.md`** (tables, repo map, Mermaid) **in the same session / PR** as the code. See `.cursor/rules/general.mdc` and Phase 6 in `docs/DEVELOPMENT_PLAN.md`.

- [ ] 6.1 — Edge case audit (all reason codes exercised)
- [ ] 6.2 — pricing_audit table verified populated
- [ ] 6.3 — README with setup instructions (include LiteLLM runbook + env)
- [ ] 6.4 — Architecture diagram (in-repo; Phase 7 can publish richer diagrams on Vercel)
- [x] 6.5 — `docs/code_flow.md` — developer code flow (module map, `PricingContext` order, Mermaid flow + sequence); **maintain on every relevant backend change** (see note above) ✅ 2026-03-24

## Phase 7 — Project presentation site (Vercel)

> Standalone explainer in `presentation/` (React + Vite + Tailwind). **Not** the Phase 5 product UI.
> Spec: `docs/presentation_site.md` · Task detail: `docs/DEVELOPMENT_PLAN.md` Phase 7.

- [ ] 7.1 — Scaffold `presentation/` (React, Vite, TypeScript, Tailwind)
- [ ] 7.2 — Objectives, learning outcomes, formula + deterministic vs LLM boundaries
- [ ] 7.3 — Code flow: repo map, agents / tools / MCP / FastAPI / ADK
- [ ] 7.4 — Mermaid: flowchart + sequence (pricing pipeline)
- [ ] 7.5 — Extra artifacts: stack table, session/context summary, LiteLLM path; links to key docs
- [ ] 7.6 — Vercel deploy docs (`presentation/README.md`, root dir + build)
- [ ] 7.7 — Smoke: production build, diagrams render, live URL ✓

## Phase 8 — Guardrails / Edictum (Post-MVP)

> Add before any demo with real or realistic customer data.
> Contracts pre-defined in docs/guardrails_edictum.md — do not redesign, just implement.

- [ ] 8.1 — pip install edictum + contracts/pricing_agent.yaml
- [ ] 8.2 — Contract 1: customer data scope
- [ ] 8.3 — Contract 2: audit log integrity
- [ ] 8.4 — Contract 3: session call cap
- [ ] 8.5 — Contract 4: policy file read-only
- [ ] 8.6 — Observe mode: review CALL_WOULD_DENY logs
- [ ] 8.7 — Enforce mode: all 5 personas price correctly ✓

---

## Completed Tasks Log

| Task | Completed | Tool | Notes |
|---|---|---|---|
| 1.1 | 2026-03-24 09:24 MDT | Cursor | Created backend `pyproject.toml` and verified with `uv sync` |
| 1.2 | 2026-03-24 09:34 MDT | Cursor | Added `docker-compose.yml` with PostgreSQL pg16 + persistent volume and healthcheck |
| 1.3 | 2026-03-24 11:11 MDT | Cursor | `.env.example` + `backend/app/core/settings.py` (`get_settings`), Google/Gemini vars (not Anthropic) |
| 1.4 | 2026-03-24 11:14 MDT | Cursor | `scripts/migrations/001_initial_schema.sql`; applied via `docker compose exec … psql` ✓ |
| — | 2026-03-24 11:22 MDT | Cursor | `scripts/db_teardown.sql` + `scripts/db_teardown.sh` (drop tables; re-run migration after) |
| 1.5 | 2026-03-24 11:22 MDT | Cursor | `scripts/seed_db.py` asyncpg upsert C001–C005; compose Postgres on host **5433** (see Decisions) |
| 1.6 | 2026-03-24 11:38 MDT | Cursor | `backend/config/pricing_policy_TD_1Y.json` per dev plan |
| 1.7 | 2026-03-24 11:38 MDT | Cursor | `app/models/` — Customer, CustomerSignals, PricingPolicy (+ScoreTier, Caps), PricingRequest/Response |
| 1.8 | 2026-03-24 11:38 MDT | Cursor | `app/main.py` FastAPI + `/health`; settings env aliases; `pytest` `pythonpath` |
| 1.9 | 2026-03-24 11:38 MDT | Cursor | `scripts/run_api.sh` + `phase1_smoke.sh`; tests `test_health`, `test_policy_json`; CLAUDE run cmds use `--env-file` |
| Phase 2 | 2026-03-24 | Cursor | `app/tools/pricing_calculator.py` + `tests/test_pricing_calculator.py`; optional balance for BALANCE_UNAVAILABLE |
| Phase 3 | 2026-03-24 | Cursor | `app/db/queries.py`, `app/mcp/postgres_mcp.py`, `filesystem_mcp.py`, `mcp` dependency, `test_mcp_tools.py`, run scripts |
| Phase 3A | 2026-03-24 | Cursor | LiteLLM smoke ✓; `settings.py` loads `LITELLM_BASE_URL`, `LITELLM_API_KEY`, `LLM_MODEL`; docs/README per plan |
| 4.1 | 2026-03-24 | Cursor | `PricingContext`, `CustomerInsightAgent` (ADK `BaseAgent`), `get_customer_signals` + `FunctionTool`, `app/db/pool.py`, `tests/test_customer_insight.py` |
| 4.2 | 2026-03-24 | Cursor | `PolicyAgent`, `get_pricing_policy` + `FunctionTool`, `policy_agent_logic.py`, `policy_error_code` on context, `tests/test_policy_agent.py` |
| 4.3 | 2026-03-24 | Cursor | `PreCompliancePricing`, `compute_pre_compliance_pricing`, `PricingDecisionAgent`, `calculate_pricing` tool, `decision_error_code`, `tests/test_pricing_decision_agent.py` |
| 4.4 | 2026-03-24 | Cursor | `ComplianceAgent`, `apply_spread_caps` + `FunctionTool`, `run_compliance`, `compliance_error_code`, `tests/test_compliance_agent.py` |
| 4.5 | 2026-03-24 | Cursor | `ExplainabilityAgent`, `generate_explanation` tool, `litellm` + `acompletion`, `explainability_summary`, `explainability_error_code`, `tests/test_explainability_agent.py` |
| 4.6 | 2026-03-24 | Cursor | `adk_agents/deposit_pricing/agent.py` lazy `root_agent`, `Agent`+`LiteLlm`, `SequentialAgent` pipeline; `backend/agent.py` shim; `tests/test_root_agent.py`; README `adk web` |
| 4.7–4.9 | 2026-03-28 | Cursor | `app/api/v1/pricing.py`, `app/services/pricing_adk_runner.py` (ordered logic = `pricing_pipeline`), `pricing_audit` on success; `scripts/pricing_personas_smoke.py`, `pricing_recommend_smoke.sh`; tests `test_pricing_recommend_api.py`, `test_compliance_caps_mapping.py`; LiteLLM proxy: `custom_llm_provider=openai`, `LLM_MODEL` vs `/v1/models` |
| 5.1 | 2026-03-28 | Cursor | `frontend/`: Vite+React+TS, Tailwind v4, shadcn init, proxy `/api`, README |
| 5.2 | 2026-03-28 | Cursor | `PricingInput`, `types/pricing.ts`, shadcn card/input/label |
| 5.3–5.5 | 2026-03-28 | Cursor | `PricingOutput`, `TracePanel`, `api/recommend.ts`, format/tier-badge utils, App wire + loading/errors |
| 5.6 | 2026-03-28 | Cursor | C005 ELITE demo UI; compose `demo` profile; Dockerfiles; `compose_demo.sh`; docs rollover Phase 6 |
| 6.5 | 2026-03-24 | Cursor | `docs/code_flow.md` — backend map, `PricingContext` write order, Mermaid flowchart + sequence (target E2E), test tracing notes |

---

## Decisions Log

> Record any design decisions made during dev that differ from the spec.
> This prevents re-litigating the same decisions across sessions.

| Decision | Reason | Date |
|---|---|---|
| Weighted score model (not additive) | Gaming risk with pure additive | [from spec] |
| PostgreSQL not CockroachDB | Simpler dev, pgvector-ready | [from spec] |
| Compliance Agent always mandatory | Regulatory discipline | [from spec] |
| Google ADK + LiteLLM + `LLM_MODEL` (Gemini via proxy) | ADK learning goal; Google key on LiteLLM only | 2026-03-24 |
| Docker Postgres published on host port **5433** | Avoids clash when local Postgres already uses **5432** | 2026-03-24 |
| `uv run --env-file ../.env` + `scripts/run_api.sh` | Loads repo `.env` (Google keys, DB URL) for seed/API; Pydantic also reads same files | 2026-03-24 |
| `avg_monthly_balance: Decimal \| None` | Distinguish “not calculated” (→ BALANCE_UNAVAILABLE) from true zero balance | 2026-03-24 |
| **LiteLLM** for all LLM calls (Phase 3A–4+) | Google key on proxy only; swap models via `LLM_MODEL` + LiteLLM config | 2026-03-24 |
| **`litellm` PyPI package** in backend | ADK `LiteLlm` + explainability `acompletion` require `litellm` import | 2026-03-24 |
| **`backend/adk_agents/`** for `adk web` | Isolated agents dir (only `deposit_pricing/`); avoids treating `app/` as an agent | 2026-03-24 |
| LiteLLM PyPI exclude `1.82.7`, `1.82.8` | Mar 2026 supply-chain incident; proxy Docker e.g. v1.82.3 unaffected per [advisory](https://docs.litellm.ai/blog/security-update-march-2026) | 2026-03-24 |
| MCP `log_pricing_decision(record: dict)` | One JSON object matches MCP tool schema; parsed in `parse_audit_tool_args` | 2026-03-24 |
| Phases 7 / 8 split | Phase 7 = `presentation/` Vite site on Vercel; Phase 8 = Edictum (was old Phase 7) | 2026-03-24 |
| `docs/code_flow.md` maintenance | Same PR/session as code when agent/API/context/calculator/DB pipeline shape changes | 2026-03-24 |
| FastAPI pricing uses in-process pipeline, not ADK `Runner` | `InMemorySessionService` persists state via event deltas; in-place `session.state` edits from `BaseAgent` do not round-trip on `get_session` — API calls `run_*_logic` in sequence instead | 2026-03-28 |
| LiteLLM proxy: `custom_llm_provider="openai"` + model id from `/v1/models` | Avoids `generateContent` 405 on OpenAI-compatible proxy; `LLM_MODEL` must match proxy’s listed model id | 2026-03-28 |
| `LLM_MODEL` normalization | Only versioned bare ids (`gemini-2.0-flash`) → `gemini/gemini-2.0-flash`; proxy names like `gemini-3-flash-preview` unchanged | 2026-03-28 |
