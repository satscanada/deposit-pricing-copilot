# STATUS.md — Deposit Pricing Copilot

> Single source of truth for dev progress across Cursor, VSCode, and Claude Code sessions.
> Update this file at the end of every task. Never let it go stale.

## Current Phase
Phase 1 — Foundation

## Active Task
🔄 Task 1.3 — .env.example + settings.py (pydantic-settings, DATABASE_URL, ANTHROPIC_API_KEY)

## Last Updated
2026-03-24 09:34 MDT [TOOL USED: Cursor]

---

## Phase 1 — Foundation

- [x] 1.1 — uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest) ✅ 2026-03-24 09:24 MDT
- [x] 1.2 — docker-compose.yml (pgvector/pgvector:pg16, env vars, volume mount) ✅ 2026-03-24 09:34 MDT
- [ ] 1.3 — .env.example + settings.py (pydantic-settings, DATABASE_URL, ANTHROPIC_API_KEY)
- [ ] 1.4 — DB schema SQL (customers, customer_signals, pricing_audit tables)
- [ ] 1.5 — scripts/seed_db.py (5 customer personas: C001–C005)
- [ ] 1.6 — pricing_policy_TD_1Y.json (base_rate, score_tiers, caps, signal_weights)
- [ ] 1.7 — Pydantic models (CustomerSignals, PricingRequest, PricingResponse, PricingPolicy)
- [ ] 1.8 — FastAPI app skeleton + GET /health endpoint
- [ ] 1.9 — Phase 1 smoke test: docker compose up → seed → GET /health → 200 ✓

## Phase 2 — Pricing Calculator Tool

- [ ] 2.1 — handle_defaults() — stale/missing signal logic + reason codes
- [ ] 2.2 — calculate_score() — signal evaluation + weighted sum
- [ ] 2.3 — map_score_to_tier() — score band → tier → spread
- [ ] 2.4 — apply_caps() — max_spread, segment_cap, product_cap
- [ ] 2.5 — Unit tests: all 5 tiers (boundary values)
- [ ] 2.6 — Unit tests: all caps (max_spread, segment, product)
- [ ] 2.7 — Unit tests: stale signals, missing signals, INSUFFICIENT_HISTORY
- [ ] 2.8 — pytest all green ✓

## Phase 3 — MCP Servers

- [ ] 3.1 — postgres_mcp.py: get_customer_signals(customer_id)
- [ ] 3.2 — postgres_mcp.py: log_pricing_decision(audit_record)
- [ ] 3.3 — filesystem_mcp.py: get_pricing_policy(product, tenor_months)
- [ ] 3.4 — Standalone test: call each MCP tool, verify correct data returned

## Phase 4 — Agent Orchestration

- [ ] 4.0 — Read docs/session_context_architecture.md (pre-req before any agent code)
- [ ] 4.1 — customer_insight_agent (ADK Agent, get_customer_signals tool, freshness check)
- [ ] 4.2 — policy_agent (ADK Agent, get_pricing_policy tool)
- [ ] 4.3 — pricing_decision_agent (ADK Agent, pricing_calculator tool, applies defaults)
- [ ] 4.4 — compliance_agent (ADK Agent, apply_caps tool — always runs)
- [ ] 4.5 — explainability_agent (ADK Agent, Gemini LLM — explanation + NBA)
- [ ] 4.6 — root_agent in backend/agent.py (orchestrator, sub_agents wired, GEMINI_MODEL set)
- [ ] 4.7 — adk web smoke test: C001–C005 all return correct tier + explanation
- [ ] 4.8 — FastAPI POST /api/v1/pricing/recommend (wraps ADK runner for React frontend)
- [ ] 4.9 — End-to-end test: curl C004 → PLATINUM tier response with trace ✓

## Phase 5 — Frontend

- [ ] 5.1 — React + Vite + shadcn/ui scaffold
- [ ] 5.2 — PricingInput component
- [ ] 5.3 — PricingOutput component (rate, tier badge, score breakdown)
- [ ] 5.4 — TracePanel component
- [ ] 5.5 — Connect to backend API
- [ ] 5.6 — End-to-end UI demo: C005 → ELITE tier ✓

## Phase 6 — Polish

- [ ] 6.1 — Edge case audit (all reason codes exercised)
- [ ] 6.2 — pricing_audit table verified populated
- [ ] 6.3 — README with setup instructions
- [ ] 6.4 — Architecture diagram

## Phase 7 — Guardrails / Edictum (Post-MVP)

> Add before any demo with real or realistic customer data.
> Contracts pre-defined in docs/guardrails_edictum.md — do not redesign, just implement.

- [ ] 7.1 — pip install edictum + contracts/pricing_agent.yaml
- [ ] 7.2 — Contract 1: customer data scope
- [ ] 7.3 — Contract 2: audit log integrity
- [ ] 7.4 — Contract 3: session call cap
- [ ] 7.5 — Contract 4: policy file read-only
- [ ] 7.6 — Observe mode: review CALL_WOULD_DENY logs
- [ ] 7.7 — Enforce mode: all 5 personas price correctly ✓

---

## Completed Tasks Log

| Task | Completed | Tool | Notes |
|---|---|---|---|
| 1.1 | 2026-03-24 09:24 MDT | Cursor | Created backend `pyproject.toml` and verified with `uv sync` |
| 1.2 | 2026-03-24 09:34 MDT | Cursor | Added `docker-compose.yml` with PostgreSQL pg16 + persistent volume and healthcheck |

---

## Decisions Log

> Record any design decisions made during dev that differ from the spec.
> This prevents re-litigating the same decisions across sessions.

| Decision | Reason | Date |
|---|---|---|
| Weighted score model (not additive) | Gaming risk with pure additive | [from spec] |
| PostgreSQL not CockroachDB | Simpler dev, pgvector-ready | [from spec] |
| Compliance Agent always mandatory | Regulatory discipline | [from spec] |
| Google ADK + [GEMINI_MODEL] not Anthropic SDK | Aligns with Google AI Studio key and ADK learning goal | [updated] |
