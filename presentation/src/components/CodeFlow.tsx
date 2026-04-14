import { Section } from './Section.tsx'

const modules = [
  {
    layer: 'Entry',
    path: 'backend/app/main.py',
    role: 'FastAPI app · POST /api/v1/pricing/recommend',
    accent: 'text-yellow-400',
  },
  {
    layer: 'Service',
    path: 'backend/app/services/pricing_adk_runner.py',
    role: 'Runs agents in sequence; builds PricingContext; logs to pricing_audit',
    accent: 'text-yellow-400',
  },
  {
    layer: 'Agents',
    path: 'backend/app/agents/',
    role: 'customer_insight · policy · pricing_decision · compliance · explainability',
    accent: 'text-blue-400',
  },
  {
    layer: 'ADK root',
    path: 'backend/adk_agents/deposit_pricing/agent.py',
    role: 'root_agent (SequentialAgent pipeline) — used by adk web',
    accent: 'text-blue-400',
  },
  {
    layer: 'Tools',
    path: 'backend/app/tools/pricing_calculator.py',
    role: 'Deterministic: calculate_score, map_score_to_tier, apply_caps, handle_defaults',
    accent: 'text-green-400',
  },
  {
    layer: 'MCP',
    path: 'backend/app/mcp/',
    role: 'postgres_mcp (get_customer_signals, log_pricing_decision) · filesystem_mcp (get_pricing_policy)',
    accent: 'text-purple-400',
  },
  {
    layer: 'DB queries',
    path: 'backend/app/db/queries.py',
    role: 'All SQL in one file — asyncpg, no raw SQL elsewhere',
    accent: 'text-purple-400',
  },
  {
    layer: 'Models',
    path: 'backend/app/models/',
    role: 'PricingContext · CustomerSignals · PricingPolicy · PricingRequest/Response',
    accent: 'text-slate-300',
  },
  {
    layer: 'Config',
    path: 'backend/config/pricing_policy_TD_1Y.json',
    role: 'Base rates, score tiers, caps, signal weights — filesystem_mcp reads this',
    accent: 'text-slate-300',
  },
]

const agentFlow = [
  { name: 'Customer Insight', detail: 'Reads signals from PostgreSQL · checks freshness (90-day rule)', llm: false },
  { name: 'Policy Agent', detail: 'Loads pricing policy JSON from disk via filesystem_mcp', llm: false },
  { name: 'Pricing Decision', detail: 'Calls pricing_calculator · applies signal defaults', llm: false },
  { name: 'Compliance', detail: 'Applies max_spread / segment / product caps — ALWAYS runs', llm: false },
  { name: 'Explainability', detail: 'Generates plain-language explanation + NBA via LiteLLM → Gemini', llm: true },
]

export function CodeFlow() {
  return (
    <Section id="code-flow" title="Code Flow">
      {/* Agent pipeline */}
      <div className="mb-10">
        <h3 className="mb-4 font-semibold text-slate-200">Agent Pipeline</h3>
        <div className="flex flex-wrap items-center gap-2">
          {agentFlow.map(({ name, detail, llm }, i) => (
            <div key={name} className="flex items-center gap-2">
              <div
                className={`relative group rounded-lg border px-4 py-3 text-sm cursor-default ${
                  llm
                    ? 'border-blue-800 bg-blue-950/40 text-blue-300'
                    : 'border-slate-700 bg-slate-900 text-slate-300'
                }`}
              >
                <span className="font-medium">{name}</span>
                {llm && (
                  <span className="ml-2 rounded bg-blue-900 px-1.5 py-0.5 text-xs text-blue-400">
                    LLM
                  </span>
                )}
                <div className="absolute left-1/2 top-full mt-2 hidden -translate-x-1/2 w-56 rounded-lg border border-slate-700 bg-slate-900 p-2 text-xs text-slate-400 group-hover:block z-10 shadow-lg">
                  {detail}
                </div>
              </div>
              {i < agentFlow.length - 1 && (
                <span className="text-slate-600">→</span>
              )}
            </div>
          ))}
        </div>
        <p className="mt-3 text-xs text-slate-500">
          Hover each agent to see its role. Compliance always runs — it cannot be
          skipped.
        </p>
      </div>

      {/* Module map */}
      <div>
        <h3 className="mb-4 font-semibold text-slate-200">Repository Map</h3>
        <div className="overflow-hidden rounded-lg border border-slate-800">
          <table className="w-full text-sm">
            <thead className="bg-slate-900 text-slate-500 text-xs uppercase tracking-wide">
              <tr>
                <th className="px-4 py-2 text-left">Layer</th>
                <th className="px-4 py-2 text-left">Path</th>
                <th className="px-4 py-2 text-left">Role</th>
              </tr>
            </thead>
            <tbody>
              {modules.map(({ layer, path, role, accent }) => (
                <tr
                  key={path}
                  className="border-t border-slate-800 hover:bg-slate-900/50"
                >
                  <td className={`px-4 py-2 font-semibold ${accent} text-xs`}>
                    {layer}
                  </td>
                  <td className="px-4 py-2 font-mono text-xs text-slate-400">
                    {path}
                  </td>
                  <td className="px-4 py-2 text-xs text-slate-400">{role}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs text-slate-500">
          Full walkthrough with Mermaid in{' '}
          <code className="text-slate-400">docs/code_flow.md</code>.
        </p>
      </div>
    </Section>
  )
}
