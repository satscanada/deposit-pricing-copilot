import { useCallback, useRef, useState } from 'react'

import { AlertCircle, CheckCircle2 } from 'lucide-react'

import { postPricingRecommend } from '@/api/recommend'
import { PricingInput } from '@/components/PricingInput'
import { PricingOutput } from '@/components/PricingOutput'
import { TracePanel } from '@/components/TracePanel'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import {
  DEMO_C005_ELITE_PAYLOAD,
  type ApiPricingError,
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

  const traceToShow = result?.trace ?? error?.trace ?? []

  const demoCheckPassed =
    result != null &&
    result.customer_id === 'C005' &&
    result.spread_tier === 'ELITE'

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8 p-6 pb-16">
      <header className="space-y-2 text-center lg:text-left">
        <h1 className="text-2xl font-semibold tracking-tight">
          Deposit Pricing Copilot
        </h1>
        <p className="text-muted-foreground text-sm max-w-xl">
          The form defaults to seeded persona{' '}
          <strong className="text-foreground font-medium">C005</strong> (weighted
          score → <strong className="text-foreground font-medium">ELITE</strong>
          ). Calls{' '}
          <code className="text-foreground rounded bg-muted px-1 py-0.5 font-mono text-xs">
            POST /api/v1/pricing/recommend
          </code>{' '}
          — same-origin in Docker (nginx → API) or Vite dev proxy to port 8000.
          LiteLLM stays server-side for explanations.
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
          <div className="flex w-full max-w-md flex-col gap-2 lg:max-w-none sm:flex-row sm:flex-wrap">
            <Button
              type="button"
              variant="secondary"
              disabled={loading}
              onClick={() => void handleRecommend(DEMO_C005_ELITE_PAYLOAD)}
            >
              Run C005 → ELITE (one click)
            </Button>
            <Button
              type="button"
              variant="outline"
              disabled={loading}
              onClick={() => setFormKey((k) => k + 1)}
            >
              Reset form to C005 defaults
            </Button>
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
