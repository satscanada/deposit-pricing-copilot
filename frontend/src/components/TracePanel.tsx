import { Badge } from '@/components/ui/badge'
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { ScrollArea } from '@/components/ui/scroll-area'
import { cn } from '@/lib/utils'
import type { TraceEntry } from '@/types/pricing'

export type TracePanelProps = {
  trace: TraceEntry[]
  className?: string
  title?: string
}

function statusVariant(
  status: string | undefined,
): 'default' | 'secondary' | 'destructive' | 'outline' {
  if (status === 'success') return 'secondary'
  if (status === 'error') return 'destructive'
  return 'outline'
}

export function TracePanel({
  trace,
  className,
  title = 'Pipeline trace',
}: TracePanelProps) {
  if (trace.length === 0) {
    return null
  }

  return (
    <Card className={cn('w-full', className)}>
      <CardHeader className="pb-2">
        <CardTitle className="text-base">{title}</CardTitle>
        <CardDescription>
          Agent steps, tool/MCP hints, and timings for this request.
        </CardDescription>
      </CardHeader>
      <CardContent className="min-h-0 pt-0">
        {/* Root must have a definite height: ScrollArea viewport is h-full, so max-h-* alone
            does not create a scroll box. Cap height + min-h-0 so flex layouts can shrink. */}
        <ScrollArea className="h-[min(32rem,75vh)] w-full pr-3">
          <ol className="space-y-3">
            {trace.map((entry, index) => {
              const agent = String(entry.agent ?? 'unknown')
              const status = entry.status ? String(entry.status) : undefined
              const duration =
                typeof entry.duration_ms === 'number'
                  ? `${entry.duration_ms} ms`
                  : null
              const mcp =
                Array.isArray(entry.mcp_calls) && entry.mcp_calls.length > 0
                  ? entry.mcp_calls.join(', ')
                  : null
              const llm = entry.llm === true

              return (
                <li
                  key={`trace-${index}`}
                  className="bg-muted/20 rounded-lg border p-3 text-sm"
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-muted-foreground font-mono text-xs">
                      {index + 1}.
                    </span>
                    <span className="font-medium">{agent}</span>
                    {status ? (
                      <Badge variant={statusVariant(status)}>{status}</Badge>
                    ) : null}
                    {llm ? (
                      <Badge variant="outline" className="text-xs">
                        LLM
                      </Badge>
                    ) : null}
                    {duration ? (
                      <span className="text-muted-foreground ml-auto font-mono text-xs">
                        {duration}
                      </span>
                    ) : null}
                  </div>
                  {mcp ? (
                    <p className="text-muted-foreground mt-1 font-mono text-xs">
                      MCP: {mcp}
                    </p>
                  ) : null}
                  {Array.isArray(entry.reason_codes) &&
                  entry.reason_codes.length > 0 ? (
                    <p className="text-muted-foreground mt-1 text-xs">
                      {entry.reason_codes.join(', ')}
                    </p>
                  ) : null}
                  <details className="mt-2">
                    <summary className="text-muted-foreground cursor-pointer text-xs">
                      Raw JSON
                    </summary>
                    <pre className="mt-2 max-h-40 overflow-auto rounded-md bg-background p-2 font-mono text-[11px] leading-snug">
                      {JSON.stringify(entry, null, 2)}
                    </pre>
                  </details>
                </li>
              )
            })}
          </ol>
        </ScrollArea>
      </CardContent>
    </Card>
  )
}
