export function Hero() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-20 text-center">
      <div className="mb-4 inline-block rounded-full border border-blue-800 bg-blue-950/50 px-4 py-1 text-xs text-blue-400">
        Learning Project · Phase 7 — Presentation
      </div>
      <h1 className="mb-6 text-4xl font-bold tracking-tight text-slate-50 sm:text-5xl lg:text-6xl">
        Retail Deposit{' '}
        <span className="text-blue-400">Pricing Copilot</span>
      </h1>
      <p className="mx-auto mb-10 max-w-2xl text-lg text-slate-400">
        An AI agent orchestration learning project that produces personalised term
        deposit rate recommendations using{' '}
        <span className="text-slate-200">deterministic pricing tools</span> and{' '}
        <span className="text-slate-200">LLM explainability</span> via Google ADK
        + LiteLLM.
      </p>
      <div className="flex flex-wrap justify-center gap-3 text-sm">
        {['Google ADK', 'LiteLLM', 'FastAPI', 'PostgreSQL', 'React + Vite'].map(
          (tag) => (
            <span
              key={tag}
              className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-slate-400"
            >
              {tag}
            </span>
          ),
        )}
      </div>
    </section>
  )
}
