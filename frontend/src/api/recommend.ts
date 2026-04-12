import type { ApiPricingError, PricingRecommendPayload, PricingRecommendResponse } from '@/types/pricing'

const RECOMMEND_URL = '/api/v1/pricing/recommend'

export type PostPricingRecommendResult =
  | { ok: true; data: PricingRecommendResponse }
  | { ok: false; status: number; body: ApiPricingError }

function isAbortError(error: unknown): boolean {
  return (
    (error instanceof DOMException && error.name === 'AbortError') ||
    (error instanceof Error && error.name === 'AbortError')
  )
}

/**
 * Call FastAPI pricing recommend. Uses Vite dev proxy (`/api` → backend).
 * Re-throws `AbortError` so callers can ignore aborted requests.
 */
export async function postPricingRecommend(
  body: PricingRecommendPayload,
  signal?: AbortSignal,
): Promise<PostPricingRecommendResult> {
  let res: Response
  try {
    res = await fetch(RECOMMEND_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal,
    })
  } catch (error: unknown) {
    if (isAbortError(error)) {
      throw error
    }
    return {
      ok: false,
      status: 0,
      body: {
        error: 'Network error — is the API running on port 8000?',
        code: 'NETWORK_ERROR',
      },
    }
  }

  let json: unknown
  try {
    json = await res.json()
  } catch {
    return {
      ok: false,
      status: res.status,
      body: {
        error: 'Response was not valid JSON',
        code: 'INVALID_JSON',
      },
    }
  }

  if (!res.ok) {
    const raw = json as Partial<ApiPricingError>
    const bodyErr: ApiPricingError = {
      error: raw.error ?? res.statusText ?? 'Request failed',
      code: raw.code ?? 'UNKNOWN',
    }
    if (raw.trace && Array.isArray(raw.trace)) {
      bodyErr.trace = raw.trace as ApiPricingError['trace']
    }
    return { ok: false, status: res.status, body: bodyErr }
  }

  return { ok: true, data: json as PricingRecommendResponse }
}
