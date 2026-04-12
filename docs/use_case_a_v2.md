# Retail Deposit Relationship Pricing Copilot — Use Case A (v2)

## Use Case A — Dynamic Deposit Pricing Recommendation

### Purpose
Provide a **dynamic, relationship-based deposit pricing recommendation** for a customer,
using configurable spread logic based on behavioral and relationship signals.

This is the **core pricing engine use case**, reusable for:
- new deposits
- renewals
- pricing simulations
- campaign-based offers

---

## Business Scenario

A relationship manager or pricing engine needs to determine:

> What personalized deposit rate should we offer this customer based on their overall relationship value?

This is not limited to maturity — it is a **general dynamic pricing capability**.

---

## Key Principle

```
Final Rate = Base Rate + Personalized Spread
```

| Component | Source |
|---|---|
| Base Rate | Pricing policy (product + tenor) |
| Personalized Spread | Weighted relationship score mapped to spread tier |

### Why Weighted Score (not pure additive)

Pure additive spread accumulation allows gaming — a customer marginally qualifying on 7
signals outprices a high-value customer qualifying strongly on 2. Instead:

1. Each signal contributes a **weighted score** (0–100 total)
2. Score maps to a **spread tier**
3. Tier determines the spread, subject to caps

This is easier to explain to compliance and regulators.

---

## Spread Scoring Model

### Signal Weights

| Signal | Condition | Score Points |
|---|---|---|
| avg_monthly_balance | >= 100K | 30 |
| has_investment_product | true | 20 |
| product_holding_count | >= 3 | 15 |
| intl_remittance_count | >= 2 | 10 |
| salary_credit_count | >= 3 | 10 |
| local_transfer_count | >= 10 | 5 |
| tenure_months | > 24 | 5 |
| customer_segment | PREMIUM | 5 |

**Total possible: 100 points**

### Score-to-Spread Tier Mapping (config-driven)

| Score Band | Tier | Spread |
|---|---|---|
| 0–19 | STANDARD | 0.00 |
| 20–39 | SILVER | 0.03 |
| 40–59 | GOLD | 0.06 |
| 60–79 | PLATINUM | 0.10 |
| 80–100 | ELITE | 0.15 |

### Caps and Guardrails (mandatory, not optional)

| Cap | Rule |
|---|---|
| max_spread | 0.20 (absolute ceiling) |
| segment_cap | STANDARD segment max 0.05 |
| product_cap | TD_1Y max 0.15 |
| campaign_override | Can raise tier by 1 level, never exceed max_spread |

---

## Data Gaps and Defaults

**Critical: signals may be missing or stale. System must never error — apply defaults.**

| Scenario | Behaviour | Reason Code |
|---|---|---|
| Account < 3 months old | Score = 0, Spread = 0.00 | INSUFFICIENT_HISTORY |
| avg_monthly_balance not yet calculated | Treat as 0 | BALANCE_UNAVAILABLE |
| Signal data older than 90 days | Score signal as 0, flag staleness | STALE_DATA |
| Customer not found | Return 400 with structured error | CUSTOMER_NOT_FOUND |
| Policy not found for product+tenor | Return 400 with structured error | POLICY_NOT_FOUND |

These defaults must be enforced in the Pricing Decision Agent before any spread calculation.

---

## Customer Signals

### Core (fetched from PostgreSQL)
- avg_monthly_balance
- local_transfer_count (last 90 days)
- intl_remittance_count (last 90 days)
- salary_credit_count (last 90 days)
- product_holding_count
- has_investment_product
- tenure_months
- customer_segment
- signal_freshness_date ← **new: required for staleness check**

### Optional Extensions (Phase 2)
- balance_trend (INCREASING / STABLE / DECREASING)
- deposit_concentration_ratio
- digital_engagement_score
- churn_risk_score

---

## Example User Prompt

> What rate should we offer customer C123 for a 1-year term deposit of 100,000?

---

## System Steps

### Step 1 — Fetch Customer Relationship Signals
From PostgreSQL via MCP:
- all core signals
- signal_freshness_date

### Step 2 — Validate Signal Freshness
In Pricing Decision Agent (before scoring):
- flag stale signals (> 90 days)
- apply zero defaults for stale/missing signals
- generate reason codes

### Step 3 — Fetch Pricing Policy
From filesystem MCP:
- base rate for product + tenor
- score-to-spread tier config
- cap rules
- campaign rules (if applicable)

### Step 4 — Calculate Relationship Score
Deterministic tool (no LLM):
- evaluate each signal against weight conditions
- sum score points
- map to spread tier

### Step 5 — Apply Caps and Guardrails
Compliance Agent (mandatory):
- apply max_spread cap
- apply segment cap
- apply product cap
- apply campaign override if active

### Step 6 — Generate Recommendation
Explainability Agent:
- structured JSON output
- human-readable explanation
- next best action

---

## Expected Output

```json
{
  "use_case": "dynamic_deposit_pricing",
  "customer_id": "C123",
  "product": "TD_1Y",
  "deposit_amount": 100000,
  "base_rate": 4.25,
  "relationship_score": 65,
  "spread_tier": "PLATINUM",
  "personalized_spread": 0.10,
  "final_rate": 4.35,
  "score_breakdown": {
    "avg_monthly_balance": 30,
    "has_investment_product": 0,
    "product_holding_count": 15,
    "intl_remittance_count": 10,
    "salary_credit_count": 10,
    "local_transfer_count": 0,
    "tenure_months": 0,
    "customer_segment": 0
  },
  "caps_applied": ["product_cap_TD_1Y"],
  "stale_signals": [],
  "reason_codes": ["HIGH_BALANCE", "MULTI_PRODUCT", "ACTIVE_REMITTANCE"],
  "explanation": "Customer scores 65/100 (PLATINUM tier) driven by high balance, multi-product holding, and active remittance activity. Spread of 0.10 applied within TD_1Y product cap.",
  "next_best_action": "Customer does not hold an investment product. Cross-selling would add 20 points, potentially moving to ELITE tier on next renewal.",
  "data_quality": {
    "signal_freshness_date": "2025-02-15",
    "stale_signals": [],
    "missing_signals": []
  }
}
```

---

## Agent Flow

### Orchestration (dynamic agent count, not fixed)

```
UI Request
  → Orchestrator Agent
      → Customer Insight Agent   → PostgreSQL MCP
      → Policy Agent             → Filesystem MCP
      → Pricing Decision Agent   → Pricing Calculator Tool
      → Compliance Agent         → (always runs, not optional)
      → Explainability Agent
  → Structured Response
```

### Agent Responsibilities

| Agent | Responsibility | LLM? |
|---|---|---|
| Orchestrator | Route, coordinate, handle errors | Yes |
| Customer Insight | Fetch + validate signals from PostgreSQL | No (tool call) |
| Policy Agent | Fetch base rate + tier config from filesystem | No (tool call) |
| Pricing Decision | Score calculation + tier mapping + defaults | No (deterministic) |
| Compliance | Apply caps, validate guardrails | No (deterministic) |
| Explainability | Generate human explanation + NBA | Yes |

---

## Required Tools

### Pricing Calculator Tool
- deterministic, no LLM
- inputs: signals + policy config
- outputs: score, tier, spread, caps_applied, reason_codes, stale_signals

### Mock Data Generator Tool
- generates PostgreSQL seed data
- generates customer personas (low/mid/high value)
- generates policy config files

---

## Database — PostgreSQL

### Why PostgreSQL (not CockroachDB)
- Simpler local dev setup
- Native pgvector support if needed later
- Familiar to most developers
- Sufficient for learning project scale

### Schema

```sql
-- customers
CREATE TABLE customers (
  customer_id VARCHAR PRIMARY KEY,
  customer_segment VARCHAR NOT NULL DEFAULT 'STANDARD',
  tenure_months INTEGER NOT NULL DEFAULT 0,
  created_at TIMESTAMP DEFAULT NOW()
);

-- customer_signals (refreshed periodically)
CREATE TABLE customer_signals (
  customer_id VARCHAR REFERENCES customers(customer_id),
  avg_monthly_balance NUMERIC(15,2) DEFAULT 0,
  local_transfer_count INTEGER DEFAULT 0,
  intl_remittance_count INTEGER DEFAULT 0,
  salary_credit_count INTEGER DEFAULT 0,
  product_holding_count INTEGER DEFAULT 0,
  has_investment_product BOOLEAN DEFAULT FALSE,
  signal_freshness_date DATE NOT NULL,  -- staleness check
  updated_at TIMESTAMP DEFAULT NOW(),
  PRIMARY KEY (customer_id)
);

-- pricing_audit (immutable log)
CREATE TABLE pricing_audit (
  id SERIAL PRIMARY KEY,
  customer_id VARCHAR,
  product VARCHAR,
  deposit_amount NUMERIC(15,2),
  base_rate NUMERIC(5,4),
  relationship_score INTEGER,
  spread_tier VARCHAR,
  personalized_spread NUMERIC(5,4),
  final_rate NUMERIC(5,4),
  caps_applied JSONB,
  reason_codes JSONB,
  requested_at TIMESTAMP DEFAULT NOW()
);
```

---

## UI Expectations

### Input Panel
- Customer selector (ID or name search)
- Product selector (TD_1Y for MVP)
- Deposit amount
- Tenor
- Model selector

### Output Panel
- Base rate / Spread / Final rate
- Score breakdown (per signal)
- Tier badge
- Explanation text
- NBA suggestion

### Trace Panel
- Agents invoked (with timing)
- MCP calls made
- Tools executed
- Data quality flags (stale/missing signals)

---

## Acceptance Criteria

System is complete when it can:

1. Fetch customer signals from PostgreSQL MCP
2. Detect and handle stale/missing signals with defaults
3. Fetch pricing policy from filesystem MCP
4. Calculate weighted relationship score deterministically
5. Map score to spread tier
6. Apply mandatory caps via Compliance Agent
7. Return structured pricing output with reason codes
8. Show explanation, NBA, and data quality in UI
9. Log every pricing decision to pricing_audit table

---

## MVP Scope

### Include
- One product: TD_1Y
- One pricing policy file
- Weighted score model with 5 tiers
- Stale/missing signal defaults
- Mandatory compliance cap check
- PostgreSQL with audit logging
- Basic UI with trace panel

### Exclude
- Approval workflows
- Booking / core banking integration
- Balance trend / churn signals (Phase 2)
- pgvector / semantic search (on-demand, Phase 2)
- Production data integration
