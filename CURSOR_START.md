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

Phases **1–4** and **3A** are complete (foundation, calculator, **MCP**, **LiteLLM**, ADK agents, **`POST /api/v1/pricing/recommend`**). Next: **Phase 5** — product UI in **`frontend/`** (React + Vite + shadcn/ui). See **STATUS.md**, **docs/DEVELOPMENT_PLAN.md**.

**Later phases (roadmap):** **5** = product UI (`frontend/`). **6** = polish. **7** = **presentation** site — React/Vite/Tailwind in `presentation/`, Mermaid diagrams, **Vercel** deploy (`docs/presentation_site.md`). **8** = **Edictum** guardrails (was previously numbered Phase 7).

---

## PASTE THIS — PHASE 5 (current)

```
You are a senior frontend engineer helping build a Retail Deposit Pricing Copilot UI.
Learning focus: React + Vite + shadcn/ui, calling FastAPI only (no browser → LiteLLM).

## READ FIRST (in order)

1. CLAUDE.md / docs/CLAUDE.md        (stack, API contract)
2. docs/DEVELOPMENT_PLAN.md          (Phase 5 tasks)
3. docs/code_flow.md                 (pricing pipeline + trace shape)
4. STATUS.md                         (next task: 5.x)

API: POST /api/v1/pricing/recommend — body: customer_id, product, tenor_months, deposit_amount; response includes trace[], explanation, next_best_action.

Do not write code until you have read 1–4 (at minimum 2 + 4 for a new session). Confirm: "Read context. Current phase: [X]. Next task: [id + name]."

## Rules

1. One task from STATUS.md per session (e.g. 5.1 only) unless user bundles explicitly.
2. Browser talks to FastAPI only — LLM stays server-side.
3. Update STATUS.md after each task (✅ + time; next 🔄).
4. When a **whole phase** finishes, roll this file per CURSOR_START.md ## After each phase ends.

## Session goal — Phase 5

Scaffold frontend/, PricingInput / PricingOutput / TracePanel, wire to POST /api/v1/pricing/recommend, loading and error states.

If the next task is unclear, ask. Do not guess.
```

---

## STATUS.md template (fresh clone / reset)

Live **STATUS.md** in the repo is authoritative. For a reset, align with this shape:

```markdown
# STATUS.md — Deposit Pricing Copilot

## Current Phase
Phase 5 — Frontend (React + Vite + shadcn/ui)

## Active Task
🔄 Task 5.1 — React + Vite + shadcn/ui scaffold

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
