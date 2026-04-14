import { useCallback, useRef, useState } from 'react'

import { AlertCircle, CheckCircle2, RotateCcw } from 'lucide-react'

import { postPricingRecommend } from '@/api/recommend'
import { PricingInput } from '@/components/PricingInput'
import { PricingOutput } from '@/components/PricingOutput'
import { TracePanel } from '@/components/TracePanel'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import {
  DEMO_C005_ELITE_PAYLOAD,
  SEED_CUSTOMERS,
  type ApiPricingError,
  pricingPayloadForCustomer,
  type PricingRecommendPayload,
  type PricingRecommendResponse,
} from '@/types/pricing'

function isAbortError(error: unknown): boolean {
  return (
    (error instanceof DOMException && error.name === 'AbortError') ||
    (error instanceof Error && error.name === 'AbortError')
  )
}

function App() {
  const abortRef = useRef<AbortController | null>(null)
  const [formKey, setFormKey] = useState(0)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<PricingRecommendResponse | null>(null)
  const [error, setError] = useState<ApiPricingError | null>(null)

  const handleRecommend = useCallback(
    async (payload: PricingRecommendPayload) => {
      abortRef.current?.abort()
      const ac = new AbortController()
      abortRef.current = ac

      setLoading(true)
      setError(null)
      setResult(null)

      try {
        const outcome = await postPricingRecommend(payload, ac.signal)
        if (!outcome.ok) {
          setError(outcome.body)
          return
        }
        setResult(outcome.data)
      } catch (e: unknown) {
        if (isAbortError(e)) {
          return
        }
        setError({
          error: 'Unexpected error while calling the API.',
          code: 'CLIENT_ERROR',
        })
      } finally {
        if (!ac.signal.aborted) {
          setLoading(false)
        }
      }
    },
    [],
  )

  const handleClearUi = useCallback(() => {
    abortRef.current?.abort()
    abortRef.current = null
    setResult(null)
    setError(null)
    setLoading(false)
    setFormKey((k) => k + 1)
  }, [])

  const traceToShow = result?.trace ?? error?.trace ?? []

  const demoCheckPassed =
    result != null &&
    result.customer_id === 'C005' &&
    result.spread_tier === 'ELITE'

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8 p-6 pb-16">
      <header className="space-y-4 text-center lg:text-left">
        <div className="flex flex-col items-center gap-3 sm:flex-row sm:items-start sm:justify-between">
          <h1 className="text-2xl font-semibold tracking-tight">
            Deposit Pricing Copilot
          </h1>
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="gap-1.5"
            onClick={handleClearUi}
            title="Abort any in-flight request, clear results and trace, reset the form to C005 defaults"
          >
            <RotateCcw className="size-4" aria-hidden />
            Clear UI
          </Button>
        </div>
        <p className="text-muted-foreground text-sm max-w-2xl">
          Seeded personas <strong className="text-foreground font-medium">C001–C005</strong>{' '}
          (see <code className="text-xs">scripts/seed_db.py</code>) are available in the
          customer dropdown. Default is <strong className="text-foreground font-medium">C005</strong>{' '}
          for the Phase 5.6 ELITE demo. Requests use{' '}
          <code className="text-foreground rounded bg-muted px-1 py-0.5 font-mono text-xs">
            POST /api/v1/pricing/recommend
          </code>{' '}
          — Docker nginx → API or Vite proxy to :8000. LiteLLM stays server-side for explanations.
        </p>
      </header>

      <div className="grid gap-8 lg:grid-cols-2 lg:items-start">
        <div className="flex flex-col items-center gap-4 lg:items-stretch">
          <PricingInput
            key={formKey}
            defaultValues={DEMO_C005_ELITE_PAYLOAD}
            onSubmit={handleRecommend}
            disabled={loading}
            submitLabel={loading ? 'Running…' : 'Get recommendation'}
            className="max-w-md lg:max-w-none"
          />
          <div className="flex w-full max-w-md flex-col gap-3 lg:max-w-none">
            <div>
              <p className="text-muted-foreground mb-2 text-xs font-medium tracking-wide uppercase">
                Quick run (same product / tenor / deposit)
              </p>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5">
                {SEED_CUSTOMERS.map(({ id, short }) => (
                  <Button
                    key={id}
                    type="button"
                    variant={id === 'C005' ? 'secondary' : 'outline'}
                    size="sm"
                    className="h-auto min-h-9 flex-col gap-0.5 py-2 text-center"
                    disabled={loading}
                    onClick={() => void handleRecommend(pricingPayloadForCustomer(id))}
                  >
                    <span className="font-mono text-xs font-semibold">{id}</span>
                    <span className="text-muted-foreground max-w-full truncate text-[10px] leading-tight font-normal">
                      {short}
                    </span>
                  </Button>
                ))}
              </div>
            </div>
            <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap">
              <Button
                type="button"
                variant="secondary"
                disabled={loading}
                onClick={() => void handleRecommend(DEMO_C005_ELITE_PAYLOAD)}
              >
                Demo: C005 → ELITE (one click)
              </Button>
            </div>
          </div>
        </div>

        <div
          className="flex min-h-[120px] flex-col gap-4"
          aria-busy={loading}
        >
          {loading ? (
            <p
              className="text-muted-foreground text-sm"
              aria-live="polite"
            >
              Running pricing pipeline…
            </p>
          ) : null}

          {error ? (
            <Alert variant="destructive">
              <AlertCircle className="size-4" />
              <AlertTitle>{error.code}</AlertTitle>
              <AlertDescription>{error.error}</AlertDescription>
            </Alert>
          ) : null}

          {demoCheckPassed ? (
            <Alert>
              <CheckCircle2 className="size-4" />
              <AlertTitle>Phase 5.6 demo check passed</AlertTitle>
              <AlertDescription>
                C005 returned <strong>ELITE</strong> as expected (see{' '}
                <code className="text-xs">scripts/seed_db.py</code> persona C005).
              </AlertDescription>
            </Alert>
          ) : null}

          {result && !loading ? <PricingOutput result={result} /> : null}
        </div>
      </div>

      <TracePanel trace={traceToShow} />
    </div>
  )
}

export default App
