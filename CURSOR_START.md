# CURSOR START PROMPT — Deposit Pricing Copilot

> Paste this entire prompt into Cursor's composer when starting a new session.
> It loads context efficiently, sets reasoning boundaries, and tells Cursor
> exactly how to track progress across sessions.

---

## PASTE THIS INTO CURSOR COMPOSER AT SESSION START

```
You are a senior Python/FastAPI engineer helping build a Retail Deposit Pricing Copilot.
This is a learning project focused on AI agent orchestration, MCP tools, and deterministic
pricing logic in a banking context.

## FIRST — READ THESE FILES BEFORE ANYTHING ELSE

Read in this order:
1. CLAUDE.md                    (root — quick context and do-nots)
2. docs/CLAUDE.md               (full stack, agent chain, signal weights)
3. docs/DEVELOPMENT_PLAN.md     (phases, tasks, repo structure)
4. STATUS.md                    (current phase, completed tasks, next task)
   → If STATUS.md does not exist, create it using the template in CURSOR_START.md

**If starting Phase 4 (agents):** also read `docs/session_context_architecture.md`
before generating any agent code. It defines `PricingContext`, session lifetime,
and the rule that agents never pass data via return values.

Do NOT generate any code until you have read all four files.
Confirm with: "Read context. Current phase: [X]. Next task: [task name]."

## REASONING AND CONTEXT RULES

These rules keep context windows from bloating:

1. THINK SMALL — work on ONE task per composer session
   → Never try to complete a whole phase in one session
   → If a task feels large, ask me to split it first

2. CONFIRM BEFORE CODING — state what you are about to build in 2-3 sentences
   → Wait for my "go ahead" before generating code
   → This catches misunderstandings before they waste tokens

3. NO SPECULATIVE CODE — only build what the current task requires
   → Do not add future features, extra endpoints, or "nice to have" logic
   → Do not scaffold files for phases we haven't started

4. SHORT REASONING — keep chain-of-thought inside the composer, not in chat
   → If you need to reason through something, do it in a short bullet list (max 5 bullets)
   → Do not explain every line of code you write

5. ONE FILE AT A TIME — when creating or editing files, do them sequentially
   → Show me the file, confirm it looks right, then move to the next
   → Do not generate 5 files at once

6. UPDATE STATUS.md AFTER EVERY TASK
   → Mark the completed task with ✅ and timestamp
   → Set the next task as IN PROGRESS
   → This is how we track state across sessions

## CURRENT SESSION GOAL

Check STATUS.md → find the first task marked [ ] or 🔄 IN PROGRESS → work only on that.

If you are unsure which task to work on, ask me. Do not guess.
```

---

## STATUS.md TEMPLATE

Create this file at repo root when starting Phase 1.
Update it at the end of every task — this is your cross-session memory.

```markdown
# STATUS.md — Deposit Pricing Copilot

> Single source of truth for dev progress across Cursor, VSCode, and Claude Code sessions.
> Update this file at the end of every task. Never let it go stale.

## Current Phase
Phase 1 — Foundation

## Active Task
🔄 Task 1.1 — uv workspace + pyproject.toml setup

## Last Updated
[DATE] [TOOL USED: Cursor / VSCode+Claude / Claude Code]

---

## Phase 1 — Foundation

- [ ] 1.1 — uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest)
- [ ] 1.2 — docker-compose.yml (pgvector/pgvector:pg16, env vars, volume mount)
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
| (none yet) | | | |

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
```

---

## HOW TO USE ACROSS TOOLS

### Cursor (AI-assisted coding)
1. Open composer (Cmd+I or Ctrl+I)
2. Paste the start prompt above
3. Cursor reads the 4 files and confirms active task
4. Work one task per composer session
5. At end: ask Cursor to update STATUS.md before closing

### VSCode + Claude (code review / architecture)
Start messages with:
```
Read docs/CLAUDE.md and STATUS.md first.
Current task is [X]. I want to [review / discuss / design] — not generate code yet.
```

### Claude Code CLI (bulk file generation / refactoring)
```bash
claude "Read CLAUDE.md and STATUS.md. 
Current task: [2.2 calculate_score()]. 
Generate only this function in backend/app/tools/pricing_calculator.py.
Do not generate other functions or files."
```

---

## TASK DISCIPLINE — RULES TO FOLLOW YOURSELF

These apply to you as the developer, not just the AI:

**One task per session.** Finish 1.1 before starting 1.2.
Even if Cursor offers to do 1.1 through 1.5 in one go — decline.
Smaller sessions = less context bloat = fewer hallucinations.

**Update STATUS.md before you close Cursor.**
If you skip this, the next session starts blind.
Treat it like a git commit — it's your save point.

**Never paste large files into the composer.**
Reference them by path. Let Cursor read them with its file tool.
Pasting adds tokens; file references do not.

**When Cursor generates unexpected code — stop.**
Say: "That's not what task [X] requires. Let's scope back to [specific thing]."
Do not let sessions drift into unrequested features.

**If a task takes more than 2 Cursor sessions — it's too big.**
Split it: update STATUS.md with 2.2a and 2.2b, then work each one.
