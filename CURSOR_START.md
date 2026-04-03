# CURSOR START PROMPT — Deposit Pricing Copilot

> **Current work: Phase 6 — Polish.** Paste the fenced block below into Cursor composer for new sessions.

---

## After each phase ends — update this file (do not skip)

When every task in a phase is ✅ in `STATUS.md`:

1. **`STATUS.md`** — Point `Current Phase` / `Active Task` at the next phase.
2. **`CURSOR_START.md`** — Replace the primary **PASTE THIS** block with the next phase’s read list + session goal (see `docs/DEVELOPMENT_PLAN.md`), update this top blurb, and refresh the **STATUS.md template** example below.
3. **`docs/DEVELOPMENT_PLAN.md`** — Mark the finished phase complete if not already.

**Human:** If the AI forgets the rollover, ask: “Roll prompts to the next phase per CURSOR_START.md.”

---

## Done so far

Phases **1–5**, **3A**, and **4** are complete (foundation through **product UI** in `frontend/`, Docker `demo` profile, C005 → ELITE demo). Next: **Phase 6** — polish, edge-case audit, README/runbook hardening, optional diagram. **Phase 7** = `presentation/` on Vercel. **Phase 8** = Edictum guardrails.

---

## PASTE THIS — PHASE 6 (current)

```
You are a senior engineer polishing the Retail Deposit Pricing Copilot (FastAPI + ADK + Postgres + React UI).

## READ FIRST (in order)

1. CLAUDE.md / docs/CLAUDE.md
2. docs/DEVELOPMENT_PLAN.md — Phase 6 tasks
3. docs/code_flow.md — pipeline + browser/API paths
4. STATUS.md — next task: 6.x

Confirm: "Read context. Current phase: [X]. Next task: [id + name]."

## Rules

1. One task from STATUS.md per session unless the user bundles explicitly.
2. If you change the pricing execution path (agents, `PricingContext`, pricing routes, calculator boundaries, pipeline DB/MCP usage), update docs/code_flow.md in the same change.
3. Update STATUS.md after each task (✅ + time; next 🔄).
4. When Phase 6 is fully ✅, roll CURSOR_START.md to Phase 7 per ## After each phase ends.

## Session goal — Phase 6

Edge-case coverage, audit verification, README/runbook (LiteLLM), optional architecture diagram; keep docs accurate.
```

---

## STATUS.md template (fresh clone / reset)

Live **STATUS.md** in the repo is authoritative. For a reset, align with this shape:

```markdown
# STATUS.md — Deposit Pricing Copilot

## Current Phase
Phase 6 — Polish

## Active Task
🔄 Task 6.1 — Edge case audit (all reason codes exercised)

## Last Updated
[DATE] [TOOL]

---

(Full phase checklists: Phases 1–8 in live **STATUS.md** — includes Phase 7 presentation / Vercel and Phase 8 Edictum.)
```

---

## How to use

**Cursor:** Composer → paste **PASTE THIS — PHASE 6** above → work one task → update **STATUS.md** (and **CURSOR_START.md** if a full phase just completed).

**VSCode / Claude (no code):**  
`Read docs/CLAUDE.md, docs/code_flow.md, and STATUS.md. Current task: [6.x]. [Review / design only].`

**Claude Code CLI (narrow generation):**  
`Read CLAUDE.md and STATUS.md. Implement only task 6.x in [path]. No other files unless required.`

---

## Task discipline (you + AI)

- Finish one numbered task before starting the next; split in STATUS.md if a task spans multiple sessions.
- Close each session with **STATUS.md** updated.
- Do not paste huge files into the composer — reference paths.
