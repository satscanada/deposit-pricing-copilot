# Deposit Pricing Copilot — Presentation Site

**Live site:** https://presentation-plum-three.vercel.app

Static explainer for the [Retail Deposit Pricing Copilot](../README.md) project.
Covers objectives, core formula, agent code flow, Mermaid diagrams, and full stack summary.

Built with **React + Vite + TypeScript + Tailwind CSS v4 + Mermaid**.

---

## Local development

```bash
cd presentation
npm install
npm run dev        # http://localhost:5173
```

## Production build

```bash
npm run build      # output: presentation/dist/
npm run preview    # serve dist/ locally on :4173
```

---

## Deploying to Vercel

### Via Vercel dashboard (recommended for first deploy)

1. Import the GitHub repository.
2. Set **Root Directory** → `presentation`
3. **Framework Preset** → `Vite`
4. **Build Command** → `npm run build` (default)
5. **Output Directory** → `dist` (default)
6. No environment variables needed for a static explainer.
7. Click **Deploy**.

### Via Vercel CLI

```bash
# From repo root — Vercel CLI will detect Vite in presentation/
cd presentation
npx vercel --prod
# When prompted: root directory = .  (you are already inside presentation/)
```

Or link the project first, then deploy:

```bash
npx vercel link          # link to Vercel project
npx vercel env pull      # optional — no env vars needed for static site
npx vercel --prod        # deploy to production
```

### vercel.json (optional)

If you want to configure from the repo root instead of setting Root Directory in the dashboard,
create `presentation/vercel.json`:

```json
{
  "framework": "vite",
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "installCommand": "npm install"
}
```

---

## Relationship to other apps

| Path | Purpose |
|---|---|
| `frontend/` | Phase 5 — product UI (shadcn/ui, calls FastAPI API) |
| `presentation/` | Phase 7 — this static explainer site (Vercel) |
| `backend/` | FastAPI + agents + MCP servers |

---

## Package manager

`npm` — same as `frontend/`. Lock file committed (`package-lock.json`).
