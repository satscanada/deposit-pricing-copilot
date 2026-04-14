import { useEffect, useRef } from 'react'
import mermaid from 'mermaid'
import { Section } from './Section.tsx'

// Neutral/light theme on a light card so labels stay readable on the dark page.
// (Dark theme + custom themeVariables was producing low-contrast or empty fills
// in production — especially sequence actors and edge labels.)
mermaid.initialize({
  startOnLoad: false,
  theme: 'neutral',
  securityLevel: 'strict',
  fontFamily: 'ui-sans-serif, system-ui, sans-serif',
  themeVariables: {
    background: '#f8fafc',
    primaryColor: '#e2e8f0',
    primaryTextColor: '#0f172a',
    secondaryColor: '#f1f5f9',
    secondaryTextColor: '#1e293b',
    tertiaryColor: '#cbd5e1',
    tertiaryTextColor: '#0f172a',
    lineColor: '#64748b',
    mainBkg: '#f8fafc',
    nodeBorder: '#64748b',
    clusterBkg: '#f1f5f9',
    titleColor: '#0f172a',
    edgeLabelBackground: '#ffffff',
    actorBkg: '#e2e8f0',
    actorBorder: '#64748b',
    actorTextColor: '#0f172a',
    actorLineColor: '#64748b',
    signalColor: '#334155',
    signalTextColor: '#0f172a',
    labelBoxBkgColor: '#e2e8f0',
    labelBoxBorderColor: '#64748b',
    labelTextColor: '#0f172a',
    loopTextColor: '#0f172a',
    noteBkgColor: '#fef9c3',
    noteTextColor: '#422006',
    noteBorderColor: '#ca8a04',
    activationBorderColor: '#64748b',
    activationBkgColor: '#cbd5e1',
    sequenceNumberColor: '#ffffff',
  },
})

interface DiagramProps {
  id: string
  definition: string
  caption: string
}

function MermaidDiagram({ id, definition, caption }: DiagramProps) {
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    async function render() {
      if (!ref.current) return
      try {
        const { svg } = await mermaid.render(id, definition)
        // Diagram definitions are static in source (not user-controlled).
        // Avoid DOMPurify here: it can strip SVG attributes Mermaid relies on for text fill.
        if (ref.current) ref.current.innerHTML = svg
      } catch (err) {
        console.error('Mermaid render error', err)
        if (ref.current) {
          const msg = document.createTextNode('Diagram failed to render.')
          ref.current.replaceChildren(msg)
        }
      }
    }
    void render()
  }, [id, definition])

  return (
    <figure className="overflow-hidden rounded-xl border border-slate-700 bg-slate-100 shadow-sm">
      <div
        ref={ref}
        className="diagram-host overflow-x-auto p-4 text-slate-900 [&_svg]:mx-auto [&_svg]:max-h-none [&_svg]:max-w-full"
      />
      <figcaption className="border-t border-slate-200 bg-slate-50 px-4 py-2 text-center text-xs text-slate-600">
        {caption}
      </figcaption>
    </figure>
  )
}

const flowchart = `
flowchart TD
    A([HTTP POST /api/v1/pricing/recommend]) --> B[pricing_adk_runner]
    B --> C[Customer Insight Agent]
    C -->|get_customer_signals| D[(PostgreSQL)]
    D --> C
    C --> E[Policy Agent]
    E -->|get_pricing_policy| F[/pricing_policy_TD_1Y.json/]
    F --> E
    E --> G[Pricing Decision Agent]
    G -->|calculate_score + map_to_tier| H[pricing_calculator.py]
    H --> G
    G --> I[Compliance Agent]
    I -->|apply_caps - always runs| H2[pricing_calculator.py]
    H2 --> I
    I --> J[Explainability Agent]
    J -->|acompletion| K[LiteLLM Proxy]
    K -->|Gemini API| L[Google AI Studio]
    L --> K
    K --> J
    J --> M[log_pricing_decision]
    M --> D
    M --> N([PricingRecommendResponse])
`

const sequence = `
sequenceDiagram
    participant Client
    participant FastAPI
    participant CIAgent as Customer Insight
    participant PolAgent as Policy Agent
    participant PricAgent as Pricing Decision
    participant CompAgent as Compliance
    participant ExpAgent as Explainability
    participant PG as PostgreSQL
    participant FS as Filesystem
    participant LiteLLM

    Client->>FastAPI: POST /api/v1/pricing/recommend
    FastAPI->>CIAgent: run(PricingContext)
    CIAgent->>PG: get_customer_signals(customer_id)
    PG-->>CIAgent: CustomerSignals
    CIAgent-->>FastAPI: context.customer_signals set

    FastAPI->>PolAgent: run(PricingContext)
    PolAgent->>FS: get_pricing_policy(product, tenor)
    FS-->>PolAgent: PricingPolicy JSON
    PolAgent-->>FastAPI: context.policy set

    FastAPI->>PricAgent: run(PricingContext)
    PricAgent->>PricAgent: calculate_score() + map_score_to_tier()
    PricAgent-->>FastAPI: context.pre_compliance_pricing set

    FastAPI->>CompAgent: run(PricingContext)
    CompAgent->>CompAgent: apply_caps() - always executes
    CompAgent-->>FastAPI: context.final_rate set

    FastAPI->>ExpAgent: run(PricingContext)
    ExpAgent->>LiteLLM: acompletion - summary max 500 tokens
    LiteLLM-->>ExpAgent: explanation + NBA
    ExpAgent-->>FastAPI: context.explanation set

    FastAPI->>PG: log_pricing_decision(audit record)
    FastAPI-->>Client: PricingRecommendResponse
`

export function Diagrams() {
  return (
    <Section id="diagrams" title="Architecture Diagrams">
      <div className="grid gap-10 lg:grid-cols-1">
        <MermaidDiagram
          id="mermaid-flow"
          definition={flowchart}
          caption="Fig 1 — Orchestration flowchart: HTTP request through agents, tools, MCP, and LiteLLM proxy"
        />
        <MermaidDiagram
          id="mermaid-seq"
          definition={sequence}
          caption="Fig 2 — Sequence diagram: intra-request message flow across all 5 agents"
        />
      </div>
    </Section>
  )
}
