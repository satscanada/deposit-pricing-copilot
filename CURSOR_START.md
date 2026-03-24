# CURSOR START PROMPT — Deposit Pricing Copilot

> **Current work: Phase 3 — MCP Servers.** Paste the fenced block below into Cursor composer for new sessions.

---

## After each phase ends — update this file (do not skip)

When every task in a phase is ✅ in `STATUS.md`:

1. **`STATUS.md`** — Point `Current Phase` / `Active Task` at the next phase.
2. **`CURSOR_START.md`** — Replace the primary **PASTE THIS** block with the next phase’s read list + session goal (see `docs/DEVELOPMENT_PLAN.md`), update this top blurb, and refresh the **STATUS.md template** example below.
3. **`docs/DEVELOPMENT_PLAN.md`** — Mark the finished phase complete if not already.

**Human:** If the AI forgets the rollover, ask: “Roll prompts to the next phase per CURSOR_START.md.”

---

## Done so far

Phases **1–2** are complete (foundation + deterministic `pricing_calculator`). Details: **STATUS.md**, **docs/DEVELOPMENT_PLAN.md**. Active coding is **Phase 3** only unless you are fixing earlier work.

---

## PASTE THIS — PHASE 3 (current)

```
You are a senior Python/FastAPI engineer helping build a Retail Deposit Pricing Copilot.
Learning focus: AI agent orchestration, MCP tools, deterministic pricing in banking.

## READ FIRST (in order)

1. CLAUDE.md                    (root — context and do-nots)
2. docs/CLAUDE.md               (stack, agents, signal weights)
3. docs/DEVELOPMENT_PLAN.md     (Phase 3: MCP tasks)
4. STATUS.md                    (next task: 3.x)

Optional context: backend/app/tools/pricing_calculator.py (what agents will call later).

**Phase 4+ (agents):** read docs/session_context_architecture.md before agent code.

Do not write code until you have read 1–4. Confirm: "Read context. Current phase: [X]. Next task: [id + name]."

## Rules

1. One task from STATUS.md per session (e.g. 3.1 only).
2. Say what you will build in 2–3 sentences; wait for "go ahead" before coding.
3. No extra scope — no ADK wiring or pricing API routes unless the task says so.
4. Short reasoning only (max ~5 bullets).
5. Prefer one file at a time for large changes.
6. Update STATUS.md after each task (✅ + time; next 🔄).
7. When a **whole phase** finishes, roll this file per CURSOR_START.md ## After each phase ends.

## Session goal — Phase 3

**MCP Servers:** implement under backend/app/mcp/ per DEVELOPMENT_PLAN — PostgreSQL tools
(get_customer_signals, log_pricing_decision), filesystem tool (get_pricing_policy), then standalone tests (3.4).

If the next task is unclear, ask. Do not guess.
```

---

## STATUS.md template (fresh clone / reset)

Live **STATUS.md** in the repo is authoritative. For a reset, align with this shape:

```markdown
# STATUS.md — Deposit Pricing Copilot

## Current Phase
Phase 3 — MCP Servers

## Active Task
🔄 Task 3.1 — postgres_mcp.py: get_customer_signals(customer_id)

## Last Updated
[DATE] [TOOL]

---

(Full phase checklists: copy from docs/DEVELOPMENT_PLAN.md or keep in sync with the live STATUS.md in this repo.)
```

---

## How to use

**Cursor:** Composer → paste **PASTE THIS — PHASE 3** above → work one task → update **STATUS.md** (and **CURSOR_START.md** if a full phase just completed).

**VSCode / Claude (no code):**  
`Read docs/CLAUDE.md and STATUS.md. Current task: [3.x]. [Review / design only].`

**Claude Code CLI (narrow generation):**  
`Read CLAUDE.md and STATUS.md. Implement only task 3.x in [path]. No other files unless required.`

---

## Task discipline (you + AI)

- Finish one numbered task before starting the next; split in STATUS.md if a task spans multiple sessions.
- Close each session with **STATUS.md** updated.
- Do not paste huge files into the composer — reference paths.
