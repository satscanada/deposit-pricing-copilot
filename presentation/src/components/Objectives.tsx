import { Section } from './Section.tsx'

const outcomes = [
  'Understand AI agent orchestration patterns (Google ADK)',
  'Implement deterministic pricing logic separate from LLM reasoning',
  'Route LLM calls through a self-hosted LiteLLM proxy (Google AI Studio key isolation)',
  'Build custom MCP servers for PostgreSQL and filesystem access',
  'Separate compliance logic (always-on caps enforcement) from optional LLM steps',
  'Wire a full-stack demo: PostgreSQL → FastAPI → ADK Agents → React UI',
]

export function Objectives() {
  return (
    <Section id="objectives" title="Objectives &amp; Learning Outcomes">
      <p className="mb-6 text-slate-400">
        This is a <strong className="text-slate-200">learning project</strong>{' '}
        for AI agent orchestration, MCP tool patterns, and deterministic pricing
        logic in a retail banking context. The system produces a personalised term
        deposit rate for a customer based on their relationship signals.
      </p>
      <ul className="space-y-3">
        {outcomes.map((item, i) => (
          <li key={i} className="flex items-start gap-3 text-slate-300">
            <span className="mt-1 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-blue-900 text-xs text-blue-400 font-bold">
              {i + 1}
            </span>
            {item}
          </li>
        ))}
      </ul>
    </Section>
  )
}
