# PROJECT GUIDE — Retail Deposit Pricing Copilot

> **What this file is:** The single entry point that explains every file in
> this project — what it does, when to read it, and how it fits together.
> Start here if you are new to this repo, returning after a break, or
> onboarding someone else.
>
> **What this project is:** A learning project to understand AI agent
> orchestration, MCP tool patterns, deterministic pricing logic, and
> guardrails in a retail banking context. Produces personalised deposit
> rate recommendations using Google ADK + Gemini.

---

## Quick Orientation

```
deposit-pricing-copilot/
│
├── README.md                  ← Setup, scripts, phase status (start here for install)
├── PROJECT_GUIDE.md           ← YOU ARE HERE — file map and reading order
│
├── CLAUDE.md                  ← Claude Code CLI entry point (terse, task-oriented)
├── CURSOR_START.md            ← Cursor session start prompt + STATUS.md template
├── STATUS.md                  ← Live task tracker (committed; update every session)
│
├── docs/
│   ├── quickstart.md              ← Docker: start / stop / DB cleanup (see scripts/docker_*.sh)
│   ├── use_case_a_v2.md           ← Business spec and requirements (source of truth)
│   ├── DEVELOPMENT_PLAN.md        ← Phase plan, repo structure, design rules (Phases 1–8)
│   ├── code_flow.md               ← Developer code walkthrough + Mermaid (Phase 6.5)
│   ├── presentation_site.md       ← Phase 7 spec — Vercel presentation app
│   ├── CLAUDE.md                  ← Full project context for AI assistants
│   ├── llm_value_viewpoint.md     ← Why LLM is used (and where it must not be)
│   ├── session_context_architecture.md  ← How sessions and context work
│   └── guardrails_edictum.md      ← Guardrails intro (Edictum → Phase 8)
│
├── presentation/                  ← Phase 7 — React/Vite/Tailwind explainer (Vercel)
├── frontend/                      ← Phase 5 — product UI (Vite + shadcn; Docker + nginx in compose `demo`)
│
└── .cursor/rules/
    ├── general.mdc            ← Always-on coding rules
    ├── backend.mdc            ← FastAPI + Pydantic rules (backend/ files)
    ├── agents.mdc             ← Agent + MCP rules
    ├── adk.mdc                ← Google ADK specific rules
    └── database.mdc           ← PostgreSQL + asyncpg rules
```

---

## File-by-File Reference

### `PROJECT_GUIDE.md` ← this file
**What:** Master orientation document.
**When to read:** First time in the repo. After a long break. When onboarding someone.
**Do not edit** unless the project structure itself changes.

---

### `README.md`
**What:** Human-facing quick start — clone URL, prerequisites, `.env`, Docker, seed, run API, **product UI** (`frontend/`), optional **`./scripts/docker_up.sh`**, pytest, script table.
**When to read:** Before first local run. When sharing the repo (GitHub landing page).
**Key contents:** Phases **1–5** complete; **Phase 6** polish next; points to `STATUS.md` and `docs/DEVELOPMENT_PLAN.md`.

---

### `CLAUDE.md` (root)
**What:** Terse context document designed for Claude Code CLI (`claude` command).
Claude Code reads this automatically when run from the repo root.
**When to read:** Before running `claude` commands. Quick reminder of do-nots.
**Key contents:**
- Project summary in 5 lines
- Repo layout (important paths only)
- Frequent task checklists (add a signal, add a cap, add an agent)
- Running commands (`docker compose up`, `uv run pytest`, etc.)
- What Claude Code must never do

**Tool:** Claude Code CLI primarily. Also useful as a quick-reference card.

---

### `CURSOR_START.md`
**What:** Cursor composer **start prompts** (one marked *current* for your phase), the
**`STATUS.md` template**, and a mandatory **## After each phase ends** checklist.
**When to read:** At the start of every Cursor session; at the end of any session that
finishes a **whole phase**.

#### Part 1 — The Start Prompt
Copy the fenced block under **`## PASTE THIS — PHASE N SESSION START (current)`**
(or the generic Phase 3+ block if that is current) and paste it into Cursor's composer
(Cmd+I / Ctrl+I).

This prompt:
- Tells Cursor which docs to read before generating code (phase-specific list)
- Sets reasoning rules (one task per session, confirm before coding, update `STATUS.md`)
- **Rule 7 / phase rollover:** when every task in a phase is ✅ in `STATUS.md`, update
  **`CURSOR_START.md`** in the same session so the next phase’s prompt becomes *current*
  (see **## After each phase ends** in that file). You should not need to remind the AI
  each time if this rule is followed.

**Never skip this prompt.** Starting a Cursor session without it means
Cursor has no context, will generate code based on assumptions, and will
not track progress.

#### Part 2 — The `STATUS.md` Template
The template under `## STATUS.md TEMPLATE` is the canonical layout for
`STATUS.md`. The repo includes a populated `STATUS.md` — keep it updated.
It contains:
- All phases and tasks as checkboxes
- Completed tasks log (updated each session)
- Decisions log (permanent record of architectural choices)

If you clone and `STATUS.md` is missing (e.g. old fork), copy the template
from `CURSOR_START.md` → `## STATUS.md TEMPLATE`.

**Tool:** Cursor exclusively.

---

### `STATUS.md`
**What:** Live task tracker. The single source of truth for where you are.
**When to read/update:** Every Cursor session — read at start, update at end.
**How to create:** Copy the template from `CURSOR_START.md` if the file is absent.

Structure:
```
Current Phase: Phase X
Active Task: 🔄 X.Y — task name
Last Updated: [date] [tool]

Phase 1 checkboxes...
Phase 2 checkboxes...
...
Completed Tasks Log
Decisions Log
```

**Critically important:** The Decisions Log prevents re-litigating past
choices across sessions. Every architectural decision (why PostgreSQL,
why weighted scoring, why ADK, etc.) is recorded here with a reason.

---

### `docs/use_case_a_v2.md`
**What:** The business specification. The source of truth for what the
system is supposed to do.
**When to read:** Before any Phase 1 or Phase 2 work. When you are unsure
whether a feature belongs in scope.

Key sections:
- **Key Principle** — the pricing formula and why weighted score (not additive)
- **Spread Scoring Model** — signal weights, tier table, caps table
- **Data Gaps and Defaults** — stale/missing signal behaviour (critical)
- **Expected Output** — the exact JSON shape the API must return
- **Agent Responsibilities table** — which agents use LLM, which do not
- **MVP Scope** — what is in and out of Phase 1–6

If you are ever uncertain about a requirement, this file is the answer.
Do not rely on memory.

---

### `docs/DEVELOPMENT_PLAN.md`
**What:** The engineering plan — repo structure, phase breakdown, config
formats, DB schema, customer personas, and design rules.
**When to read:** Phase 1 setup. When scaffolding the repo structure.
When you need the exact JSON format for the pricing policy config.

Key sections:
- **Repository Structure** — the full directory tree to create
- **Phase Breakdown** — Phases 1–8 with explicit task lists and deliverables
- **Pricing Policy Config Format** — the exact JSON structure for
  `pricing_policy_TD_1Y.json`
- **Customer Personas** — C001–C005 seed data with expected tier for each
- **Key Design Rules** — 8 rules enforced in code review (rule 8 = guardrails)
- **Phase 7 — Presentation** — Vite/Tailwind explainer in `presentation/`, Vercel deploy
- **Phase 8 — Guardrails** — post-MVP Edictum task list

**Note:** Phase 8 (Edictum) is explicitly post-MVP. Start it only after the
core product path is stable (typically through Phase 5–6). Phase 7 (presentation)
is a separate Vercel deployable explainer and can be built in parallel once
the architecture is settled.

---

### `docs/CLAUDE.md`
**What:** Full project context for AI assistants — Cursor, VSCode+Claude,
and Claude Code. The most comprehensive technical reference in the repo.
**When to read:** When starting Phase 4 (agents). When you need the full
stack table or agent chain. When explaining the project to an AI assistant
for a review or architecture session.

Key sections:
- **Session and Context Management** — quick reference table + 5 rules
  (full detail in `session_context_architecture.md`)
- **Guardrails — Edictum** — one-paragraph intro, points to full doc
- **Google ADK** — agent base class pattern, `root_agent` entry point,
  model placeholder, `adk web` dev tip
- **Agent Chain** — orchestrator → all sub-agents → flow diagram
- **Pricing Score Model** — signal weights table
- **Stale/Missing Signal Handling** — all 5 scenarios with reason codes
- **File Locations** — where everything lives
- **When Writing Code** — Pydantic v2, async, typing rules
- **What NOT to Do** — 7 explicit prohibitions

---

### `docs/llm_value_viewpoint.md`
**What:** Architecture decision document answering "why do we need an LLM
at all if this is just rule-based pricing?"
**When to read:** Before Phase 4 (to understand which agents use LLM and
why). When someone questions the architecture. Good content for LinkedIn/GitBook.

The core argument:
- The pricing engine is rule-based and must stay that way
- LLM adds value in exactly 3 places: unstructured input parsing,
  human explanation generation, and next best action reasoning
- LLM must never touch Layer 3 (calculation, caps, audit)
- The 3-layer mental model diagram (Language → Orchestration → Calculation)

---

### `docs/session_context_architecture.md`
**What:** Detailed architecture document covering the four context problems
in this system and how each is solved.
**When to read:** Before Phase 4 (mandatory — listed as task 4.0 in STATUS.md).
Before building the FastAPI session endpoint in Phase 4.8.

The four problems and solutions:
1. **Intra-request** → `PricingContext` Pydantic object passed through
   agent chain. Every agent reads/writes its designated fields.
2. **Conversational (multi-turn)** → ADK `InMemorySessionService` +
   `last_pricing_result` only in state (30-min TTL)
3. **Persistent (cross-day)** → `pricing_audit` table, not a session store
4. **LLM token budget** → structured summary only (~700 tokens/request total)

Contains the full `PricingContext` model definition — copy this directly
when building Phase 4 models.

---

### `docs/presentation_site.md`
**What:** Spec for the **Phase 7** presentation app — React + Vite + Tailwind under `presentation/`,
deployed on **Vercel**, with Mermaid diagrams and project narrative. Distinct from the Phase 5 product UI (`frontend/`).
**When to read:** Before scaffolding task 7.1 in `STATUS.md`. When setting up the monorepo Vercel project (root = `presentation`).

---

### `docs/code_flow.md`
**What:** **Code-first** tour of the backend: directory map, which module writes which `PricingContext` fields,
Mermaid **flowchart** (package dependencies) and **sequence** (target pricing request through agents).
**When to read:** Before editing agents, DB layer, or calculator; when onboarding a new developer to the Python tree.
**When to update:** **Whenever** pipeline code changes — same session/PR as the code (not only after 4.6/4.8). Trigger list is at the top of the file; `STATUS.md` Phase 6 and `.cursor/rules/general.mdc` repeat the rule.

---

### `docs/guardrails_edictum.md`
**What:** Introduction to Edictum as the guardrails layer.
No implementation — concept, rationale, and pre-defined contracts only.
**When to read:** Phase 8 (post-MVP). Or when explaining to stakeholders
why system-prompt safety instructions are not sufficient.

Contains:
- The GAP problem (why LLMs bypass their own instructions via tool calls)
- 4 pre-defined contracts specific to this system (with YAML)
- Where guardrails fit in the agent architecture diagram
- Banking-specific regulatory argument
- The 3-line implementation starting point

---

### `.cursor/rules/general.mdc`
**What:** Always-on Cursor rules applied to every file in the repo.
**Trigger:** `alwaysApply: true` — Cursor loads this automatically.
**Contents:** Code style, error handling, naming conventions, comment rules.
You do not need to reference this manually — Cursor applies it silently.

---

### `.cursor/rules/backend.mdc`
**What:** Backend-specific rules for FastAPI, Pydantic v2, DB, and the
pricing calculator.
**Trigger:** Activates automatically when editing `backend/**/*.py`.
**Key rules:** All routes must use `APIRouter`, response models must be
explicit Pydantic types, pricing calculator must be pure functions only,
Compliance Agent always runs before Explainability.

---

### `.cursor/rules/agents.mdc`
**What:** Agent and MCP rules — the agent contract pattern, which agents
use LLM, the trace output format.
**Trigger:** Activates automatically when editing `backend/app/agents/`
or `backend/app/mcp/`.
**Key rules:** Agents never do math inline, agents return typed Pydantic
models not raw dicts, Compliance Agent is never conditional.

---

### `.cursor/rules/adk.mdc`
**What:** Google ADK-specific rules — agent base class, `root_agent` entry
point, model env var, `adk web` usage.
**Trigger:** Activates automatically when editing `backend/app/agents/`
or `backend/agent.py`.
**Key rules:** Model read from `LLM_MODEL` + LiteLLM URL/key (never hardcoded);
sub-agents composed via `sub_agents=[...]` (never called directly); tool
docstrings must be accurate (ADK feeds them to the model).

---

### `.cursor/rules/database.mdc`
**What:** PostgreSQL, asyncpg, and query layer rules.
**Trigger:** Activates automatically when editing `backend/app/db/`
or `scripts/`.
**Key rules:** All SQL in `queries.py` only, `pricing_audit` is
append-only, always use `asyncpg.create_pool` (never per-request
connections), staleness check logic.

---

## How the Files Connect

```
You sit down to work
  │
  ├─ First time ever?
  │    Read PROJECT_GUIDE.md (this file)
  │    Read docs/use_case_a_v2.md  (understand what you're building)
│    Read docs/DEVELOPMENT_PLAN.md  (understand all phases)
│    Open STATUS.md (or create from CURSOR_START.md template if missing)
│    Continue from current phase (e.g. Phase 2 — pricing calculator)
  │
  ├─ Returning to work?
  │    Open STATUS.md → find active task
  │    Open Cursor → paste CURSOR_START.md prompt → Cursor reads STATUS.md
  │
  ├─ Using Claude Code CLI?
  │    CLAUDE.md (root) is auto-loaded
  │    Give narrow task: "Generate only [specific function]"
  │
  ├─ Architecture review / discussion in VSCode+Claude?
  │    Attach docs/CLAUDE.md + relevant docs/ file
  │    Frame as review, not code generation
  │
  └─ Starting Phase 4?
       Read docs/session_context_architecture.md before writing agent code
       Read .cursor/rules/adk.mdc to understand ADK agent pattern
       Mark task 4.0 complete in STATUS.md before 4.1
```

---

## The Right Reading Order for a New Developer

If you are reading this repo for the first time, this is the order that
builds understanding correctly:

| Order | File | Why This Order |
|---|---|---|
| 1 | `PROJECT_GUIDE.md` | Orientation — you know what exists and why |
| 2 | `docs/use_case_a_v2.md` | Business context — understand what you're building |
| 3 | `docs/llm_value_viewpoint.md` | Architecture mindset — where LLM fits and doesn't |
| 4 | `docs/DEVELOPMENT_PLAN.md` | Engineering plan — phases, structure, rules |
| 5 | `docs/CLAUDE.md` | Full technical context — stack, agents, signals |
| 6 | `docs/session_context_architecture.md` | Context flow — before any agent code |
| 7 | `docs/guardrails_edictum.md` | Safety — understand the gap before Phase 8 (Edictum) |
| 8 | `README.md` | Install and run — Docker, `.env`, scripts |
| 9 | `CURSOR_START.md` | Workflow — STATUS.md, Cursor rules |

Reading 1–7 (and `README.md` if you are setting up locally) before writing code takes about 45–60 minutes.
It prevents several days of re-work.

---

## Tool Usage Summary

| Tool | Primary Files Used | When |
|---|---|---|
| **Cursor** | `CURSOR_START.md` prompt + `STATUS.md` + `.cursor/rules/*.mdc` | All coding sessions |
| **Claude Code CLI** | `CLAUDE.md` (root, auto-loaded) | Bulk generation, refactoring |
| **VSCode + Claude** | `docs/CLAUDE.md` + specific `docs/*.md` (attached) | Review, architecture, discussion |
| **adk web** | `backend/agent.py` (auto-loaded by ADK) | End-to-end agent testing (Phase 4) |

---

## The Initial Cursor Prompt

Use this to start every Cursor session. Copy the entire block.

```
You are a senior Python/FastAPI engineer helping build a Retail Deposit
Pricing Copilot. This is a learning project focused on AI agent
orchestration, MCP tools, and deterministic pricing logic in a banking
context. Stack: Python 3.12, FastAPI, PostgreSQL, Google ADK, Gemini.

STEP 1 — READ CONTEXT (do this before anything else):
Read these files in order:
  1. CLAUDE.md
  2. docs/CLAUDE.md
  3. docs/DEVELOPMENT_PLAN.md
  4. STATUS.md  ← if missing, create from CURSOR_START.md template

If starting Phase 4: also read docs/session_context_architecture.md

After reading, confirm:
"Read context. Current phase: [X]. Active task: [task ID + name]."
Do not generate any code until you have confirmed.

STEP 2 — REASONING RULES (follow these every session):
1. ONE TASK — work only on the active task in STATUS.md. If it feels
   large, propose a split before starting.
2. CONFIRM BEFORE CODING — state what you are about to build in 2–3
   sentences. Wait for "go ahead" before generating code.
3. NO SPECULATION — build only what the current task requires. No
   future features, no extra scaffolding.
4. ONE FILE AT A TIME — show each file, confirm, then move on.
5. UPDATE STATUS.md — mark the task ✅ with today's date and set the
   next task to 🔄 IN PROGRESS before we close the session.

STEP 3 — THIS SESSION:
Check STATUS.md. Find the first task marked [ ] or 🔄.
That is our goal today. Confirm it, then wait for my go-ahead.
```

---

## Key Architectural Rules (quick reference)

These rules are enforced across all files. If Cursor or any AI tool
suggests something that violates these, stop and correct it.

| Rule | Why |
|---|---|
| Pricing calculator is deterministic — no LLM | Regulated calculation must be reproducible |
| Compliance Agent always runs — never optional | Regulatory guardrail, not a feature |
| Agents orchestrate, tools calculate | Keeps LLM out of pricing math |
| All signals have defaults — never error on missing data | Stale/new accounts must still return a response |
| Every decision logged to `pricing_audit` (append-only) | Audit trail required in banking |
| No raw SQL outside `queries.py` | Single place to audit all DB access |
| Never send raw DB records to the LLM | Keeps token cost low, model quality high |
| `LLM_MODEL` + LiteLLM from env/settings — never hardcoded | Model swap via proxy / env without code change |
| `InMemorySessionService` for MVP — no Redis | No over-engineering for a learning project |
| Guardrails (Edictum, Phase 8) are post-MVP but pre-production | Safety contracts, not optional at demo with real data |
| `presentation/` (Phase 7) is not the product API | Shareable docs site on Vercel; product UI is `frontend/` (Phase 5) |
| Pipeline code changes → update `docs/code_flow.md` | Same PR/session; see file header + `STATUS.md` Phase 6 note |

---

## Document Version History

| Version | Change | Date |
|---|---|---|
| 1.0 | Initial creation covering all 13 files | [today] |
| 1.1 | Phase 1 complete: README, STATUS in repo, scripts tree, reading order + Cursor prompt tweaks | 2026-03-24 |
| 1.2 | Plan + docs: Phase 3A LiteLLM, Phase 4+ LLM via proxy; `.env.example` / ADK rules / README aligned | 2026-03-24 |
| 1.3 | Phases 7–8: presentation site (Vercel) vs Edictum guardrails; `docs/presentation_site.md` | 2026-03-24 |
| 1.4 | `docs/code_flow.md` — ongoing maintenance rule (STATUS Phase 6, general.mdc, DEVELOPMENT_PLAN rule 11) | 2026-03-24 |

---

*This guide should be updated whenever a new file is added to the repo
or an existing file's purpose changes significantly.*
