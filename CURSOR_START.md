# CURSOR START PROMPT — Deposit Pricing Copilot

> Paste the **Phase 2** prompt below into Cursor's composer when starting a new session
> (or the generic block at the bottom for Phase 3+). Same reasoning rules apply across phases.

---

## After each phase ends — update this file (do not skip)

**Goal:** The next session’s paste prompt should always match the **next** phase so nobody has to remember to ask.

Do this in the **same Cursor session** where you mark the **last task of a phase** ✅ in `STATUS.md` (or immediately after), unless you explicitly defer:

1. **`STATUS.md`** — Phase complete: all tasks in that phase checked, `Current Phase` / `Active Task` point at the next phase.
2. **`CURSOR_START.md`** (this file):
   - Add or refresh a short **“Phase N — complete ✅”** blurb for the phase you just finished (what shipped, where to read more).
   - Rename / duplicate the fenced **“PASTE THIS — PHASE (current)”** block so it targets the **next** phase: file read order (see `docs/DEVELOPMENT_PLAN.md` for that phase’s tasks), **CURRENT SESSION GOAL** text, and any phase-specific warnings (e.g. Phase 4 → `session_context_architecture.md`).
   - Update the **top blurb** (under the title) to say which paste block is “current”.
   - Update the **`STATUS.md` template** section so example `Current Phase` / `Active Task` match the next phase (and show the completed phase as `[x]` if useful for clones).
3. **`docs/DEVELOPMENT_PLAN.md`** — If not already done, mark the finished phase complete there too.

**Cursor / AI:** When you complete the final task of a phase, treat updating `CURSOR_START.md` as part of closing the session (rule 7 in the paste prompts below). **Human:** If the AI forgets, ask once: “Roll prompts to the next phase per CURSOR_START.md.”

---

## Phase 1 — complete ✅

**Phase 1 (Foundation) is done** in this repo: Docker Postgres (`5433` on host), SQL migration +
teardown scripts, `scripts/seed_db.py` (C001–C005), `backend/config/pricing_policy_TD_1Y.json`,
Pydantic models under `backend/app/models/`, FastAPI + `GET /health`, `.env` via
`scripts/run_api.sh` / `uv run --env-file ../.env`. See **README.md**, **STATUS.md**, and
**docs/DEVELOPMENT_PLAN.md** (Phase 1 section).

New work starts at **Phase 2 — Pricing Calculator Tool** unless you are fixing Phase 1.

---

## PASTE THIS — PHASE 2 SESSION START (current)

```
You are a senior Python/FastAPI engineer helping build a Retail Deposit Pricing Copilot.
This is a learning project focused on AI agent orchestration, MCP tools, and deterministic
pricing logic in a banking context.

## FIRST — READ THESE FILES BEFORE ANYTHING ELSE

Read in this order:
1. CLAUDE.md                         (root — quick context and do-nots)
2. docs/CLAUDE.md                    (full stack, agent chain, signal weights)
3. docs/DEVELOPMENT_PLAN.md          (Phase 2 tasks and deliverables)
4. STATUS.md                         (active task — expect Phase 2, task 2.x)
5. docs/use_case_a_v2.md            — sections "Data Gaps and Defaults" and "Spread Scoring Model"
   (reason codes: STALE_DATA, INSUFFICIENT_HISTORY, BALANCE_UNAVAILABLE, etc.)

**If starting Phase 4 (agents):** also read docs/session_context_architecture.md before any agent code.

Do NOT generate any code until you have read the files above (at minimum 1–4).
Confirm with: "Read context. Current phase: [X]. Next task: [task id + name]."

## REASONING AND CONTEXT RULES

1. THINK SMALL — ONE task from STATUS.md per composer session (e.g. only 2.1 or only 2.2).
   If a task feels large, ask to split it before coding.

2. CONFIRM BEFORE CODING — state what you will build in 2–3 sentences; wait for "go ahead".

3. NO SPECULATIVE CODE — only what the current task requires; no MCP, agents, or new API routes
   unless that task explicitly says so.

4. SHORT REASONING — max 5 short bullets if you need to think out loud; do not narrate every line.

5. ONE FILE AT A TIME — create or edit files sequentially; confirm each before the next.

6. UPDATE STATUS.md AFTER EVERY TASK — ✅ + timestamp on the finished task; set next 🔄 IN PROGRESS.

7. PHASE ROLLOVER — If you just finished the **last** task of a phase (every checkbox in that phase is ✅ in STATUS.md), also update **CURSOR_START.md** in this session: next phase becomes the “PASTE THIS — PHASE N (current)” block, top blurb, and template example. Follow **## After each phase ends** at the top of CURSOR_START.md.

## CURRENT SESSION GOAL (Phase 2)

We are in Phase 2 — Pricing Calculator Tool (pure Python, no LLM, no DB inside the calculator).

Check STATUS.md → work only on the first [ ] or 🔄 task (typically 2.1 handle_defaults through 2.8 tests).

Default focus if unclear: implement deterministic logic in backend/app/tools/pricing_calculator.py
per docs/use_case_a_v2.md and backend/config/pricing_policy_TD_1Y.json; add tests in
backend/tests/test_pricing_calculator.py as each slice is done.

If you are unsure which task to work on, ask me. Do not guess.
```

---

## PASTE THIS — GENERIC SESSION START (Phase 3+ or any phase)

Use this when Phase 2 is finished or you are not in Phase 2. Same rules; swap the "CURRENT SESSION GOAL" text mentally for your phase.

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
   → If STATUS.md does not exist, create it using the template below in CURSOR_START.md

**If starting Phase 4 (agents):** also read docs/session_context_architecture.md
before generating any agent code. It defines PricingContext, session lifetime,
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

7. PHASE ROLLOVER — When the **entire current phase** is complete in STATUS.md, update **CURSOR_START.md** so the next phase has the primary paste prompt (see ## After each phase ends at the top of CURSOR_START.md). Do this before closing the session.

## CURRENT SESSION GOAL

Check STATUS.md → find the first task marked [ ] or 🔄 IN PROGRESS → work only on that.

If you are unsure which task to work on, ask me. Do not guess.
```

---

## STATUS.md TEMPLATE

The repo includes a live **STATUS.md** — keep it updated. Use this template only for a fresh clone
or reset. **Phase 1** lines below are shown as complete for reference; new projects would start with [ ].

```markdown
# STATUS.md — Deposit Pricing Copilot

> Single source of truth for dev progress across Cursor, VSCode, and Claude Code sessions.
> Update this file at the end of every task. Never let it go stale.

## Current Phase
Phase 2 — Pricing Calculator Tool

## Active Task
🔄 Task 2.1 — handle_defaults() — stale/missing signal logic + reason codes

## Last Updated
[DATE] [TOOL USED: Cursor / VSCode+Claude / Claude Code]

---

## Phase 1 — Foundation ✅ COMPLETE

- [x] 1.1 — uv workspace + pyproject.toml (FastAPI, asyncpg, pydantic v2, google-genai, google-adk, pytest)
- [x] 1.2 — docker-compose.yml (pgvector/pgvector:pg16; host port 5433)
- [x] 1.3 — .env.example + settings.py (pydantic-settings, DATABASE_URL, Google AI / Gemini env)
- [x] 1.4 — DB schema SQL (customers, customer_signals, pricing_audit tables)
- [x] 1.5 — scripts/seed_db.py (5 customer personas: C001–C005)
- [x] 1.6 — pricing_policy_TD_1Y.json (base_rate, score_tiers, caps, signal_weights)
- [x] 1.7 — Pydantic models (CustomerSignals, PricingRequest, PricingResponse, PricingPolicy)
- [x] 1.8 — FastAPI app skeleton + GET /health endpoint
- [x] 1.9 — Phase 1 smoke test: docker compose up → seed → GET /health → 200 ✓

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
2. Paste **PASTE THIS — PHASE 2 SESSION START** (or whichever block `CURSOR_START.md` marks as current)
3. Cursor reads the listed files and confirms active task
4. Work one task per composer session
5. At end: update **STATUS.md**; if a **phase** just completed, also update **CURSOR_START.md** (see **## After each phase ends**)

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

**One task per session.** Finish 2.1 before starting 2.2 (same for any phase).
Even if Cursor offers to do multiple tasks in one go — decline.
Smaller sessions = less context bloat = fewer hallucinations.

**Update STATUS.md before you close Cursor.**
If you skip this, the next session starts blind.
Treat it like a git commit — it's your save point.

**When a whole phase finishes, update CURSOR_START.md too** (next-phase paste prompt + top blurb + template). See **## After each phase ends** at the top of that file — otherwise you will keep pasting the wrong phase prompt.

**Never paste large files into the composer.**
Reference them by path. Let Cursor read them with its file tool.
Pasting adds tokens; file references do not.

**When Cursor generates unexpected code — stop.**
Say: "That's not what task [X] requires. Let's scope back to [specific thing]."
Do not let sessions drift into unrequested features.

**If a task takes more than 2 Cursor sessions — it's too big.**
Split it: update STATUS.md with 2.2a and 2.2b, then work each one.
