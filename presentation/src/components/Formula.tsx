import { Section } from './Section.tsx'

const signals = [
  { signal: 'avg_monthly_balance ≥ 100K', points: 30 },
  { signal: 'has_investment_product = true', points: 20 },
  { signal: 'product_holding_count ≥ 3', points: 15 },
  { signal: 'intl_remittance_count ≥ 2', points: 10 },
  { signal: 'salary_credit_count ≥ 3', points: 10 },
  { signal: 'local_transfer_count ≥ 10', points: 5 },
  { signal: 'tenure_months > 24', points: 5 },
  { signal: 'customer_segment = PREMIUM', points: 5 },
]

const tiers = [
  { range: '0–19', tier: 'STANDARD', spread: '0.00%' },
  { range: '20–39', tier: 'SILVER', spread: '0.10%' },
  { range: '40–59', tier: 'GOLD', spread: '0.20%' },
  { range: '60–79', tier: 'PLATINUM', spread: '0.35%' },
  { range: '80–100', tier: 'ELITE', spread: '0.50%' },
]

const deterministic = [
  'Signal scoring (weighted sum)',
  'Tier mapping (score band → tier)',
  'Spread lookup (tier → bps)',
  'Caps enforcement (compliance)',
]

const llm = [
  'Plain-language explanation of the rate',
  'Next Best Action recommendation',
  'Tone / empathy in customer narrative',
]

export function Formula() {
  return (
    <Section id="formula" title="Core Formula &amp; Boundaries">
      {/* Formula */}
      <div className="mb-10 rounded-xl border border-blue-800 bg-blue-950/30 p-6 text-center">
        <p className="text-sm text-blue-400 mb-2 font-mono">Core Formula</p>
        <p className="text-2xl font-bold text-slate-50 tracking-tight">
          Final Rate = Base Rate + Personalised Spread
        </p>
        <p className="mt-3 text-slate-400 text-sm">
          Base Rate → pricing policy JSON (product + tenor) ·
          Spread → weighted relationship score mapped to tier
        </p>
      </div>

      <div className="grid gap-8 lg:grid-cols-2">
        {/* Signal weights */}
        <div>
          <h3 className="mb-4 font-semibold text-slate-200">Signal Weights</h3>
          <div className="overflow-hidden rounded-lg border border-slate-800">
            <table className="w-full text-sm">
              <thead className="bg-slate-900 text-slate-400">
                <tr>
                  <th className="px-4 py-2 text-left">Condition</th>
                  <th className="px-4 py-2 text-right">Points</th>
                </tr>
              </thead>
              <tbody>
                {signals.map(({ signal, points }) => (
                  <tr
                    key={signal}
                    className="border-t border-slate-800 hover:bg-slate-900/50"
                  >
                    <td className="px-4 py-2 font-mono text-xs text-slate-300">
                      {signal}
                    </td>
                    <td className="px-4 py-2 text-right text-blue-400 font-semibold">
                      {points}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Score tiers */}
        <div className="flex flex-col gap-8">
          <div>
            <h3 className="mb-4 font-semibold text-slate-200">Score Tiers → Spread</h3>
            <div className="overflow-hidden rounded-lg border border-slate-800">
              <table className="w-full text-sm">
                <thead className="bg-slate-900 text-slate-400">
                  <tr>
                    <th className="px-4 py-2 text-left">Score range</th>
                    <th className="px-4 py-2 text-left">Tier</th>
                    <th className="px-4 py-2 text-right">Spread</th>
                  </tr>
                </thead>
                <tbody>
                  {tiers.map(({ range, tier, spread }) => (
                    <tr
                      key={tier}
                      className="border-t border-slate-800 hover:bg-slate-900/50"
                    >
                      <td className="px-4 py-2 font-mono text-xs text-slate-400">
                        {range}
                      </td>
                      <td className="px-4 py-2 text-slate-200 font-semibold">
                        {tier}
                      </td>
                      <td className="px-4 py-2 text-right text-green-400">
                        {spread}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* LLM vs Deterministic */}
          <div>
            <h3 className="mb-4 font-semibold text-slate-200">
              Deterministic vs LLM Boundaries
            </h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div className="rounded-lg border border-slate-700 bg-slate-900 p-4">
                <p className="mb-2 font-semibold text-slate-300">
                  Pure Python (no LLM)
                </p>
                <ul className="space-y-1 text-slate-400">
                  {deterministic.map((d) => (
                    <li key={d} className="flex items-start gap-1.5">
                      <span className="text-green-500">✓</span> {d}
                    </li>
                  ))}
                </ul>
              </div>
              <div className="rounded-lg border border-blue-900 bg-blue-950/30 p-4">
                <p className="mb-2 font-semibold text-blue-300">
                  LLM via LiteLLM
                </p>
                <ul className="space-y-1 text-slate-400">
                  {llm.map((l) => (
                    <li key={l} className="flex items-start gap-1.5">
                      <span className="text-blue-400">✦</span> {l}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Section>
  )
}
