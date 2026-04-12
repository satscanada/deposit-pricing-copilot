import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Separator } from '@/components/ui/separator'
import { formatNumber, formatPercent } from '@/lib/format'
import { tierBadgeProps } from '@/lib/tier-badge'
import { cn } from '@/lib/utils'
import type { PricingRecommendResponse } from '@/types/pricing'

export type PricingOutputProps = {
  result: PricingRecommendResponse
  className?: string
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="space-y-0.5">
      <p className="text-muted-foreground text-xs font-medium">{label}</p>
      <p className="font-mono text-sm tabular-nums">{value}</p>
    </div>
  )
}

export function PricingOutput({ result, className }: PricingOutputProps) {
  const tierProps = tierBadgeProps(result.spread_tier)
  const breakdownEntries = result.score_breakdown
    ? Object.entries(result.score_breakdown).sort(([a], [b]) =>
        a.localeCompare(b),
      )
    : []

  const capsEntries = result.caps_applied
    ? Object.entries(result.caps_applied).filter(([, v]) => v === true)
    : []

  return (
    <Card className={cn('w-full', className)}>
      <CardHeader className="border-b pb-4">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <CardTitle className="text-lg">Recommendation</CardTitle>
            <CardDescription className="mt-1">
              Request{' '}
              <span className="text-foreground font-mono text-xs">
                {result.request_id}
              </span>
            </CardDescription>
          </div>
          <Badge {...tierProps}>{result.spread_tier}</Badge>
        </div>
        <p className="text-foreground pt-2 text-3xl font-semibold tracking-tight tabular-nums">
          {formatPercent(result.final_rate)}
          <span className="text-muted-foreground ml-2 text-base font-normal">
            final rate
          </span>
        </p>
      </CardHeader>
      <CardContent className="space-y-6 pt-6">
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Base rate" value={formatPercent(result.base_rate)} />
          <Stat
            label="Personalized spread"
            value={formatPercent(result.personalized_spread)}
          />
          <Stat
            label="Relationship score"
            value={`${result.relationship_score} / 100`}
          />
          <Stat
            label="Deposit"
            value={formatNumber(result.deposit_amount, 0)}
          />
        </div>

        <div className="text-muted-foreground flex flex-wrap gap-x-4 gap-y-1 text-xs">
          <span>{result.customer_id}</span>
          <span>{result.product}</span>
          <span>{result.tenor_months} mo</span>
        </div>

        {breakdownEntries.length > 0 ? (
          <div className="space-y-2">
            <h3 className="text-sm font-medium">Score breakdown</h3>
            <div className="rounded-lg border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-muted/40 border-b text-left">
                    <th className="px-3 py-2 font-medium">Signal</th>
                    <th className="px-3 py-2 font-medium tabular-nums">Points</th>
                  </tr>
                </thead>
                <tbody>
                  {breakdownEntries.map(([key, pts]) => (
                    <tr key={key} className="border-b last:border-0">
                      <td className="text-muted-foreground px-3 py-1.5 font-mono text-xs break-all">
                        {key}
                      </td>
                      <td className="px-3 py-1.5 tabular-nums">{pts}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : null}

        {result.reason_codes.length > 0 ? (
          <div className="space-y-2">
            <h3 className="text-sm font-medium">Reason codes</h3>
            <div className="flex flex-wrap gap-1.5">
              {result.reason_codes.map((code) => (
                <Badge key={code} variant="secondary">
                  {code}
                </Badge>
              ))}
            </div>
          </div>
        ) : null}

        {capsEntries.length > 0 ? (
          <div className="space-y-2">
            <h3 className="text-sm font-medium">Caps applied</h3>
            <div className="flex flex-wrap gap-1.5">
              {capsEntries.map(([key]) => (
                <Badge key={key} variant="outline">
                  {key}
                </Badge>
              ))}
            </div>
          </div>
        ) : null}

        {result.explanation ? (
          <>
            <Separator />
            <div className="space-y-2">
              <h3 className="text-sm font-medium">Explanation</h3>
              <p className="text-muted-foreground text-sm leading-relaxed whitespace-pre-wrap">
                {result.explanation}
              </p>
            </div>
          </>
        ) : null}

        {result.next_best_action ? (
          <div className="bg-muted/30 space-y-1 rounded-lg border p-3">
            <h3 className="text-xs font-medium tracking-wide uppercase">
              Next best action
            </h3>
            <p className="text-sm leading-relaxed">{result.next_best_action}</p>
          </div>
        ) : null}
      </CardContent>
    </Card>
  )
}
