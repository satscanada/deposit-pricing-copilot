# Project presentation site (Phase 7)

**Purpose:** A **standalone** React + Vite + Tailwind app under `presentation/` that explains this repository for stakeholders and learners — objectives, stack, code flow, and diagrams — **deployable on Vercel** as a static site. It is **not** the product UI (that remains **Phase 5** → `frontend/`).

**Canonical task list:** `docs/DEVELOPMENT_PLAN.md` → Phase 7, and live checkboxes in `STATUS.md`.

## What to include

- **Narrative:** learning goals, business objective (personalised TD rate = base + spread), deterministic vs LLM boundaries.
- **Code flow:** high-level map of `backend/app/agents/`, `tools/`, `mcp/`, `models/`, ADK `agent.py`, FastAPI entry.
- **Diagrams (Mermaid):** at least one **flow** (orchestration / context) and one **sequence** (request through agents and tools). Add others if useful (e.g. LiteLLM proxy path, data stores).
- **Pointers:** links or paths to `docs/code_flow.md` (canonical **code** walkthrough with Mermaid), `docs/use_case_a_v2.md`, `docs/session_context_architecture.md`, `docs/guardrails_edictum.md` (Phase 8), and `docs/DEVELOPMENT_PLAN.md` (no need to duplicate full specs in the app).

## Vercel deployment

- **Framework preset:** Vite.
- **Root directory:** `presentation` (monorepo subfolder).
- **Build:** `npm run build` (or `pnpm` / `bun` — document the chosen package manager in `presentation/README.md`).
- **Output:** default Vite `dist/`.
- **Environment:** typically none for a static explainer; if you add analytics later, document vars in `presentation/README.md`.

## Relationship to other phases

| Phase | App | Role |
|------|-----|------|
| 5 | `frontend/` | Product copilot UI (shadcn/ui, calls FastAPI). |
| 6 | repo docs / README | Polish, audit, architecture notes in-repo. |
| 7 | `presentation/` | Public-facing walkthrough + diagrams on Vercel. |
| 8 | backend + `contracts/` | Edictum guardrails (post-MVP). |
