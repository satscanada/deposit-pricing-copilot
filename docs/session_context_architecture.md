# Session and Context Management

> **Why this document exists:** Session and context decisions affect every layer
> of the architecture. Getting this wrong means agents that forget mid-flow,
> bloated LLM calls, or conversational dead-ends. This document clarifies the
> four distinct context problems in this system and how each is solved.

---

## The Fundamental Reality

Every Gemini model call starts with zero memory.

The model does not remember the previous request. It does not remember what
the CustomerInsightAgent found. It does not remember what the RM asked two
minutes ago. Everything the model needs to do its job must be explicitly
provided in the prompt for that specific call.

"Session" and "context" are not framework features you get for free.
They are things you design and pass deliberately.

---

## Four Context Problems — Four Different Solutions

This system has four distinct context challenges. They are often confused
with each other. Each has a different solution.

```
┌─────────────────────────────────────────────────────────────────┐
│  Problem 1: Intra-Request Context                               │
│  "How does Explainability know what PricingDecision calculated?"│
│  Solution: PricingContext object passed through agent chain     │
├─────────────────────────────────────────────────────────────────┤
│  Problem 2: Conversational Context (multi-turn)                 │
│  "The RM asks a follow-up — should the agent remember C123?"   │
│  Solution: ADK session_id + last_pricing_result in state        │
├─────────────────────────────────────────────────────────────────┤
│  Problem 3: Persistent Context (cross-day)                      │
│  "RM comes back tomorrow — should system remember yesterday?"   │
│  Solution: pricing_audit table — NOT a session store            │
├─────────────────────────────────────────────────────────────────┤
│  Problem 4: LLM Context Window Budget                           │
│  "How do we keep Gemini calls small and high quality?"          │
│  Solution: Pass structured summaries — never raw data           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Problem 1 — Intra-Request Context

### The Question
How does the Explainability Agent know what signals were fetched, what score
was calculated, what tier was assigned, and what caps were applied — when each
of these is produced by a different agent?

### The Solution: PricingContext Object

A single `PricingContext` Pydantic model is created at request start and
passed through every agent in the chain. Each agent reads from it and writes
its output back to it. By the time Explainability runs, the full picture is
accumulated.

```python
# backend/app/models/pricing.py

class PricingContext(BaseModel):
    # Set at request start
    request_id: str
    customer_id: str
    product: str
    deposit_amount: Decimal
    tenor_months: int

    # Filled by CustomerInsightAgent
    signals: CustomerSignals | None = None
    stale_flags: list[str] = []

    # Filled by PolicyAgent
    policy: PricingPolicy | None = None
    base_rate: Decimal | None = None

    # Filled by PricingDecisionAgent
    relationship_score: int | None = None
    spread_tier: str | None = None
    personalized_spread: Decimal | None = None
    score_breakdown: dict[str, int] = {}
    reason_codes: list[str] = []

    # Filled by ComplianceAgent
    caps_applied: list[str] = []
    final_rate: Decimal | None = None

    # Filled by ExplainabilityAgent
    explanation: str | None = None
    next_best_action: str | None = None

    # Trace — filled incrementally by each agent
    trace: list[dict] = []
```

### The Flow

```
POST /api/v1/pricing/recommend
  → Create PricingContext(request_id=uuid, customer_id="C123", ...)
  → CustomerInsightAgent.run(context) → context.signals = {...}
  → PolicyAgent.run(context)          → context.policy = {...}
  → PricingDecisionAgent.run(context) → context.score = 65, tier = PLATINUM
  → ComplianceAgent.run(context)      → context.final_rate = 4.35
  → ExplainabilityAgent.run(context)  → context.explanation = "..."
  → Return context as PricingResponse
```

### In ADK Specifically

ADK exposes session state as a dict accessible to all agents in a run.
Map `PricingContext` into ADK's session state at orchestrator entry:

```python
# backend/agent.py
from google.adk.agents import Agent

root_agent = Agent(
    name="pricing_orchestrator",
    ...
    # ADK passes session.state to all sub-agents
    # Populate it with PricingContext at request entry
)
```

Each sub-agent reads and writes `tool_context.state` (ADK's term for
session state within a run). The `PricingContext` fields map directly.

**Key rule:** Agents never pass data to each other via return values or
direct calls. Everything flows through `PricingContext` / session state.
This is what makes the trace panel possible — every step is visible in one place.

---

## Problem 2 — Conversational Context (Multi-Turn)

### The Question
The RM asks: *"What rate for C123, 1-year TD, 100K?"*
Then asks: *"What if we did 200K instead?"*
Then asks: *"And if tenor was 2 years?"*

Should the agent remember C123 and the previous pricing result between turns?

### The Solution: ADK Session + Minimal State

ADK's session service maintains conversation history within a session.
Each request carries a `session_id`. ADK replays the turn history to the model
so follow-up questions work naturally.

**What to store in session state between turns:**

```python
# Minimal — only what's needed for follow-up questions
session_state = {
    "last_customer_id": "C123",
    "last_pricing_result": {
        "final_rate": 4.35,
        "spread_tier": "PLATINUM",
        "relationship_score": 65,
        "reason_codes": ["HIGH_BALANCE", "MULTI_PRODUCT"]
    },
    "turn_count": 3
}
```

**What NOT to store in session state:**

```python
# Do NOT accumulate raw data across turns — this bloats context fast
# Bad examples:
session_state = {
    "all_customers_fetched": [...],   # ❌ grows unboundedly
    "full_signal_history": [...],     # ❌ raw DB data in LLM context
    "all_pricing_results": [...],     # ❌ use pricing_audit table instead
}
```

### Session Lifecycle

```
RM opens pricing UI
  → Frontend generates session_id (UUID)
  → Every request includes session_id in header/body
  → ADK session service maintains turn history for this session_id
  → session_state holds only last_pricing_result

RM closes / logs out
  → Session expires (TTL: 30 minutes of inactivity)
  → session_state discarded
  → pricing_audit table retains permanent record of all decisions made
```

### Where Sessions Live

For `adk web` (development): in-memory, managed by ADK automatically.

For FastAPI + React (production): use ADK's built-in session service backed
by a lightweight store. For this learning project, in-memory is fine.
Do not add Redis or a session database — that is over-engineering for MVP.

```python
# backend/app/api/v1/pricing.py
from google.adk.sessions import InMemorySessionService

session_service = InMemorySessionService()

@router.post("/recommend")
async def recommend(request: PricingRequest):
    session = await session_service.get_or_create(
        session_id=request.session_id,
        app_name="deposit_pricing_copilot",
        user_id=request.user_id  # the RM's ID
    )
    # Pass session to ADK runner
    ...
```

---

## Problem 3 — Persistent Context (Cross-Day)

### The Question
The RM worked on customer C123 yesterday. They come back today.
Should the system remember?

### The Solution: pricing_audit Table — Not a Session Store

The answer is: **do not build cross-day session persistence.**

The `pricing_audit` table already records every pricing decision ever made
with full detail — customer, inputs, score, tier, rate, reason codes,
timestamp. That is your persistence layer. It is immutable, auditable,
and already planned.

If the RM needs to recall yesterday's recommendation:
- UI queries `GET /api/v1/pricing/history?customer_id=C123`
- Returns last N decisions from `pricing_audit`
- RM reviews and can re-run with different parameters

This is the correct banking architecture. You want the audit log as the
source of truth — not a session store that can drift or be cleared.

**What this means for implementation:**
- No Redis. No persistent session DB. No cross-session memory.
- `InMemorySessionService` is sufficient for MVP.
- `pricing_audit` handles everything that needs to outlive a session.

---

## Problem 4 — LLM Context Window Budget

### The Question
Gemini has a context window. If we're not careful, we fill it with raw
customer data, long conversation histories, and policy JSON — making
every call expensive and potentially degrading model quality.

### The Solution: Structured Summaries, Not Raw Data

The LLM (Gemini) is only used in two agents: **Orchestrator** (routing)
and **Explainability** (narrative). Neither needs raw data.

**Explainability Agent — what to send Gemini:**

```python
# Bad — sends raw signals, policy JSON, full DB record
prompt = f"Here is the customer data: {full_customer_record}
           Here is the policy: {full_policy_json}
           Generate an explanation."

# Good — sends only the computed summary
prompt = f"""Generate a relationship manager explanation for this pricing decision:

Customer tier: PLATINUM
Relationship score: 65 / 100
Final rate: 4.35% (base 4.25% + spread 0.10%)

Score drivers:
- High average balance (30 pts)
- Multi-product holding (15 pts)
- Active international remittances (10 pts)
- Salary credits (10 pts)

Caps applied: product_cap_TD_1Y
Missing signal: has_investment_product (would add 20 pts → ELITE tier)

Write 2-3 sentences for a client conversation. Then suggest one next action."""
```

The deterministic agents have already done the work. Gemini only sees
the output of that work — a compact, structured summary. This keeps every
Gemini call under ~500 tokens regardless of how complex the customer record is.

### Token Budget Rules

| Agent | Uses Gemini? | Max tokens sent | What's sent |
|---|---|---|---|
| Orchestrator | Yes | ~200 | User message + routing instructions |
| CustomerInsight | No | — | Tool call only |
| PolicyAgent | No | — | Tool call only |
| PricingDecision | No | — | Pure Python |
| Compliance | No | — | Pure Python |
| Explainability | Yes | ~500 | PricingContext summary only |

Total Gemini tokens per pricing request: **~700 input tokens**.
Fast, cheap, and the model sees exactly what it needs — nothing more.

---

## Summary: What Lives Where

| Data | Lives In | Lifetime |
|---|---|---|
| Current request data (signals, score, tier) | PricingContext object | Duration of one request |
| Last pricing result for follow-up questions | ADK InMemorySessionService | Session (30min TTL) |
| All pricing decisions ever made | pricing_audit table (PostgreSQL) | Permanent |
| Conversation turn history | ADK session state | Session (30min TTL) |
| Policy rules and base rates | pricing_policy_TD_1Y.json | Until file changes |
| LLM call content | Structured summary only | Ephemeral (not stored) |

---

## Implications for Phase 4 Development

When building agents in Phase 4, these rules apply directly:

1. **Create `PricingContext` at the start of every request** — the orchestrator
   owns this, sub-agents only read/write their designated fields

2. **Never pass data between agents via return values** — always through
   `PricingContext` / ADK session state

3. **Never send raw DB records to Gemini** — always send the computed
   `PricingContext` summary

4. **Never accumulate history in session state** — only `last_pricing_result`

5. **Use `InMemorySessionService` for MVP** — don't add Redis or a session DB

6. **Let `pricing_audit` be your persistence** — if it needs to outlive
   a session, it belongs in the audit table, not session state

---

*Document version: 1.0 — Added as part of architecture clarification*
