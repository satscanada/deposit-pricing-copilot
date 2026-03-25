# CURSOR START PROMPT — Deposit Pricing Copilot

> **Current work: Phase 4 — Agent Orchestration.** Paste the fenced block below into Cursor composer for new sessions.

---

## After each phase ends — update this file (do not skip)

When every task in a phase is ✅ in `STATUS.md`:

1. **`STATUS.md`** — Point `Current Phase` / `Active Task` at the next phase.
2. **`CURSOR_START.md`** — Replace the primary **PASTE THIS** block with the next phase’s read list + session goal (see `docs/DEVELOPMENT_PLAN.md`), update this top blurb, and refresh the **STATUS.md template** example below.
3. **`docs/DEVELOPMENT_PLAN.md`** — Mark the finished phase complete if not already.

**Human:** If the AI forgets the rollover, ask: “Roll prompts to the next phase per CURSOR_START.md.”

---

## Done so far

Phases **1–3** and **3A** are complete (foundation, calculator, **MCP**, **LiteLLM** + smoke). Next: **Phase 4** (ADK agents, `LiteLlm` → LiteLLM, orchestrator). See **STATUS.md**, **docs/DEVELOPMENT_PLAN.md**. **Before agent code:** read **`docs/session_context_architecture.md`**.

**Later phases (roadmap):** **5** = product UI (`frontend/`). **6** = polish. **7** = **presentation** site — React/Vite/Tailwind in `presentation/`, Mermaid diagrams, **Vercel** deploy (`docs/presentation_site.md`). **8** = **Edictum** guardrails (was previously numbered Phase 7).

---

## PASTE THIS — PHASE 4 (current)

```
You are a senior Python/FastAPI engineer helping build a Retail Deposit Pricing Copilot.
Learning focus: Google ADK agents, MCP tools, deterministic pricing, LLM via LiteLLM only.

## READ FIRST (in order)

1. CLAUDE.md                         (root — context and do-nots)
2. docs/CLAUDE.md                    (stack, agents, env vars)
3. docs/session_context_architecture.md   (PricingContext, session rules — before any agent code)
4. docs/DEVELOPMENT_PLAN.md          (Phase 4 tasks)
5. STATUS.md                         (next task: 4.x)

Context: MCP servers under backend/app/mcp/; pricing tool in backend/app/tools/pricing_calculator.py.
All LLM calls: ADK LiteLlm → LITELLM_BASE_URL + LITELLM_API_KEY + LLM_MODEL from settings/env — never direct Google key in app for proxy path.

Do not write code until you have read 1–5 (at minimum 1, 3, 5 for a new agent session). Confirm: "Read context. Current phase: [X]. Next task: [id + name]."

## Rules

1. One task from STATUS.md per session (e.g. 4.1 only) unless user bundles explicitly.
2. Say what you will build in 2–3 sentences; wait for "go ahead" before coding when starting cold.
3. No extra scope — orchestrator wiring is 4.6; do not build the full chain in a single 4.1 task.
4. Short reasoning only (max ~5 bullets).
5. Prefer one file at a time for large changes.
6. Update STATUS.md after each task (✅ + time; next 🔄).
7. When a **whole phase** finishes, roll this file per CURSOR_START.md ## After each phase ends.

## Session goal — Phase 4

**Agents:** customer insight → policy → pricing decision → compliance (always) → explainability (LLM via LiteLLM);
root agent in backend/agent.py; `adk web` smoke with LiteLLM up; FastAPI POST /api/v1/pricing/recommend.

If the next task is unclear, ask. Do not guess.
```

---

## STATUS.md template (fresh clone / reset)

Live **STATUS.md** in the repo is authoritative. For a reset, align with this shape:

```markdown
# STATUS.md — Deposit Pricing Copilot

## Current Phase
Phase 4 — Agent Orchestration (LLM via LiteLLM)

## Active Task
🔄 Task 4.6 — root_agent in backend/agent.py (orchestrator; LiteLlm → LITELLM_* + LLM_MODEL)

## Last Updated
[DATE] [TOOL]

---

(Full phase checklists: Phases 1–8 in live **STATUS.md** — includes Phase 7 presentation / Vercel and Phase 8 Edictum.)
```

---

## How to use

**Cursor:** Composer → paste **PASTE THIS — PHASE 4** above → work one task → update **STATUS.md** (and **CURSOR_START.md** if a full phase just completed).

**VSCode / Claude (no code):**  
`Read docs/CLAUDE.md, docs/session_context_architecture.md, and STATUS.md. Current task: [4.x]. [Review / design only].`

**Claude Code CLI (narrow generation):**  
`Read CLAUDE.md and STATUS.md. Implement only task 4.x in [path]. No other files unless required.`

---

## Task discipline (you + AI)

- Finish one numbered task before starting the next; split in STATUS.md if a task spans multiple sessions.
- Close each session with **STATUS.md** updated.
- Do not paste huge files into the composer — reference paths.
