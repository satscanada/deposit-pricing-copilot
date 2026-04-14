import { Section } from './Section.tsx'

const stackRows = [
  { layer: 'Language', technology: 'Python 3.12+', note: 'Full type hints, async/await throughout' },
  { layer: 'API', technology: 'FastAPI + Pydantic v2', note: 'POST /api/v1/pricing/recommend; structured error responses' },
  { layer: 'Database', technology: 'PostgreSQL 16', note: 'pgvector-ready; asyncpg; no ORM' },
  { layer: 'LLM', technology: 'LiteLLM proxy → Gemini', note: 'Google AI Studio key lives on proxy only; app uses LITELLM_BASE_URL + LLM_MODEL' },
  { layer: 'Agent Framework', technology: 'Google ADK', note: 'adk run / adk web; SequentialAgent pipeline; LiteLlm client' },
  { layer: 'MCP servers', technology: 'Custom (postgres_mcp, filesystem_mcp)', note: 'stdio protocol; no raw SQL outside queries.py' },
  { layer: 'Product UI', technology: 'React + Vite + shadcn/ui', note: 'frontend/ — Phase 5; calls FastAPI via Vite proxy' },
  { layer: 'Presentation', technology: 'React + Vite + Tailwind + Mermaid', note: 'presentation/ — this site; static; Vercel' },
  { layer: 'Package manager', technology: 'uv (Python) / npm (JS)', note: '' },
  { layer: 'Linting', technology: 'ruff + mypy', note: '' },
  { layer: 'Testing', technology: 'pytest', note: '92 tests; pricing calculator pure unit; DB tests opt-in' },
  { layer: 'Container', technology: 'Docker Compose', note: 'Postgres always; demo profile: API + nginx static UI' },
]

const sessionContext = [
  {
    problem: 'Data flowing between agents in one request',
    solution: 'PricingContext Pydantic object',
    where: 'Passed through each agent run() call',
  },
  {
    problem: 'Follow-up questions in same UI session',
    solution: 'InMemorySessionService + last_pricing_result only',
    where: 'ADK session service',
  },
  {
    problem: 'Cross-day / permanent history',
    solution: 'pricing_audit table query',
    where: 'PostgreSQL — not session store',
  },
  {
    problem: 'Keeping Gemini calls small',
    solution: 'Structured summary only — never raw data',
    where: 'Explainability Agent prompt (~500 tokens max)',
  },
]

const litellmPath = [
  { step: '1', label: 'App reads LITELLM_BASE_URL + LLM_MODEL from .env' },
  { step: '2', label: 'ExplainabilityAgent calls litellm.acompletion(model=LLM_MODEL, base_url=...)' },
  { step: '3', label: 'LiteLLM proxy receives OpenAI-compatible request' },
  { step: '4', label: 'Proxy maps LLM_MODEL → Google AI Studio API call' },
  { step: '5', label: 'Google AI Studio key never leaves LiteLLM container' },
  { step: '6', label: 'Swap models: update LLM_MODEL in .env — no app restart needed' },
]

const docLinks = [
  { label: 'Use case spec', path: 'docs/use_case_a_v2.md' },
  { label: 'Code flow (Mermaid)', path: 'docs/code_flow.md' },
  { label: 'Architecture diagrams (9 sections)', path: 'docs/architecture.md' },
  { label: 'Session context architecture', path: 'docs/session_context_architecture.md' },
  { label: 'Guardrails — Edictum (Phase 8)', path: 'docs/guardrails_edictum.md' },
  { label: 'Development plan', path: 'docs/DEVELOPMENT_PLAN.md' },
  { label: 'LiteLLM setup guide', path: 'docs/litellm_setup.md' },
  { label: 'Docker quickstart', path: 'docs/quickstart.md' },
]

export function Stack() {
  return (
    <Section id="stack" title="Stack, Context &amp; LiteLLM Path">
      {/* Stack table */}
      <h3 className="mb-4 font-semibold text-slate-200">Full Stack</h3>
      <div className="mb-10 overflow-hidden rounded-lg border border-slate-800">
        <table className="w-full text-sm">
          <thead className="bg-slate-900 text-slate-500 text-xs uppercase tracking-wide">
            <tr>
              <th className="px-4 py-2 text-left">Layer</th>
              <th className="px-4 py-2 text-left">Technology</th>
              <th className="px-4 py-2 text-left">Note</th>
            </tr>
          </thead>
          <tbody>
            {stackRows.map(({ layer, technology, note }) => (
              <tr key={layer} className="border-t border-slate-800 hover:bg-slate-900/50">
                <td className="px-4 py-2 font-semibold text-slate-400 text-xs">{layer}</td>
                <td className="px-4 py-2 text-slate-200 text-xs">{technology}</td>
                <td className="px-4 py-2 text-slate-500 text-xs">{note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Session context */}
      <h3 className="mb-4 font-semibold text-slate-200">Session &amp; Context Strategy</h3>
      <div className="mb-10 overflow-hidden rounded-lg border border-slate-800">
        <table className="w-full text-sm">
          <thead className="bg-slate-900 text-slate-500 text-xs uppercase tracking-wide">
            <tr>
              <th className="px-4 py-2 text-left">Context Problem</th>
              <th className="px-4 py-2 text-left">Solution</th>
              <th className="px-4 py-2 text-left">Where</th>
            </tr>
          </thead>
          <tbody>
            {sessionContext.map(({ problem, solution, where }) => (
              <tr key={problem} className="border-t border-slate-800 hover:bg-slate-900/50">
                <td className="px-4 py-2 text-slate-300 text-xs">{problem}</td>
                <td className="px-4 py-2 text-slate-200 font-medium text-xs">{solution}</td>
                <td className="px-4 py-2 text-slate-500 text-xs">{where}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* LiteLLM path */}
      <div className="mb-10">
        <h3 className="mb-4 font-semibold text-slate-200">LiteLLM Proxy Path</h3>
        <div className="flex flex-wrap gap-2">
          {litellmPath.map(({ step, label }) => (
            <div key={step} className="flex items-start gap-3 rounded-lg border border-slate-800 bg-slate-900 px-4 py-3 text-xs text-slate-400 flex-1 min-w-56">
              <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-blue-900 text-blue-400 font-bold">
                {step}
              </span>
              {label}
            </div>
          ))}
        </div>
      </div>

      {/* Doc links */}
      <div>
        <h3 className="mb-4 font-semibold text-slate-200">Key Docs</h3>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {docLinks.map(({ label, path }) => (
            <div
              key={path}
              className="rounded-lg border border-slate-800 bg-slate-900 px-4 py-3"
            >
              <p className="text-xs font-medium text-slate-300">{label}</p>
              <p className="mt-1 font-mono text-xs text-slate-500">{path}</p>
            </div>
          ))}
        </div>
      </div>
    </Section>
  )
}
