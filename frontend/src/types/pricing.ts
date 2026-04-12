/** JSON body for `POST /api/v1/pricing/recommend` (matches FastAPI `PricingRequest`). */

export type PricingRecommendPayload = {
  customer_id: string
  product: string
  tenor_months: number
  deposit_amount: number
}

/** Seeded personas in `scripts/seed_db.py`. */
export const SEED_CUSTOMER_IDS = [
  'C001',
  'C002',
  'C003',
  'C004',
  'C005',
] as const

export const DEFAULT_PRICING_PRODUCT = 'TD_1Y'

export const PRICING_PRODUCT_OPTIONS: ReadonlyArray<{
  value: string
  label: string
}> = [
  {
    value: DEFAULT_PRICING_PRODUCT,
    label: 'Term deposit — 1 year (TD_1Y)',
  },
]

export const TENOR_MONTHS_MIN = 1
export const TENOR_MONTHS_MAX = 600

/**
 * Phase 5.6 E2E demo: seeded persona **C005** (see `scripts/seed_db.py`) maps to
 * relationship score 100 → **ELITE** tier for `TD_1Y` / 12 months.
 */
export const DEMO_C005_ELITE_PAYLOAD: PricingRecommendPayload = {
  customer_id: 'C005',
  product: DEFAULT_PRICING_PRODUCT,
  tenor_months: 12,
  deposit_amount: 100_000,
}

/** One pipeline step from `PricingContext.trace` (shape varies by agent). */
export type TraceEntry = {
  agent?: string
  status?: string
  duration_ms?: number
  mcp_calls?: string[]
  llm?: boolean
  reason_codes?: string[]
} & Record<string, unknown>

/** `POST /api/v1/pricing/recommend` success body (`PricingRecommendResponse`). */
export type PricingRecommendResponse = {
  customer_id: string
  product: string
  tenor_months: number
  deposit_amount: string | number
  base_rate: string | number
  relationship_score: number
  spread_tier: string
  personalized_spread: string | number
  final_rate: string | number
  score_breakdown: Record<string, number> | null
  reason_codes: string[]
  caps_applied: Record<string, boolean> | null
  explanation: string | null
  request_id: string
  trace: TraceEntry[]
  next_best_action: string | null
}

/** Structured API errors (`JSONResponse` 400 / 500). */
export type ApiPricingError = {
  error: string
  code: string
  trace?: TraceEntry[]
}
