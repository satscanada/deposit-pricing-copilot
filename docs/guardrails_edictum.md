# Guardrails — Why and What (Edictum)

> **Scope:** Minimal introduction only. No detailed implementation in MVP.
> Guardrails are flagged here so they are not an afterthought when this
> system moves toward production or demo use.

**Engineering phase:** Edictum implementation is **Phase 8** in [`docs/DEVELOPMENT_PLAN.md`](DEVELOPMENT_PLAN.md) and [`STATUS.md`](../STATUS.md) (task checklist 8.1–8.7).

---

## The Problem This Solves

Your pricing agents use tools — `get_customer_signals`, `get_pricing_policy`,
`log_pricing_decision`. These tools touch a PostgreSQL database containing
real customer financial data.

The ADK agent framework (and every LLM-based framework) has a documented gap:

> **Models say "no" in text. Then do it anyway via tool calls.**

This is called the GAP (Generative Action Problem). Research across 6 frontier
LLMs on 17,420 datapoints across 6 regulated domains shows every model has
this gap — GPT models at 21.3%, Claude at 1.7%.

In a pricing copilot, the consequences of that gap are concrete:

| Agent misbehaviour | Without guardrails | With guardrails |
|---|---|---|
| Agent reads all customer records, not just C123 | Succeeds silently | Denied — contract: `customer_id` scope |
| Prompt injection tells agent to skip compliance | Succeeds if prompt is convincing | Denied — contract enforced outside model |
| Agent writes to `pricing_audit` with modified rate | Succeeds | Denied — contract: audit table is read-only to agents |
| Runaway loop calls `get_customer_signals` 500 times | Runs until rate limit | Denied — contract: session call cap |

System prompts and agent instructions do not protect against this.
They are enforced by the model — and the model can be convinced otherwise.

---

## What Edictum Is

Edictum enforces deterministic contracts on AI agent tool calls. Before your
agent reads a file, queries a database, or calls an API — Edictum checks the
call against YAML contracts and denies it if it violates a contract.

Key properties relevant to this project:

- **Deterministic** — verdict is computed outside the model, cannot be prompt-injected
- **Fail-closed** — if the contract engine errors, the tool call is denied by default
- **Zero runtime dependencies** — `pip install edictum`, no infrastructure
- **MIT licensed** — free to use, open source core
- **ADK-compatible** — works via a tool wrapper, 3 lines added to existing code

---

## The Contracts That Matter for This System

These are the four contracts worth defining when you add Edictum.
Not implementing now — just naming them so they are not forgotten.

### Contract 1 — Customer Scope
```yaml
# Prevent agent from fetching data for any customer other than the one in the request
contract: customer_data_scope
tool: get_customer_signals
rule: args.customer_id == session.requested_customer_id
on_deny: BLOCK
```

### Contract 2 — Audit Log Integrity
```yaml
# Prevent agents from calling the audit log tool with a modified final_rate
contract: audit_rate_integrity
tool: log_pricing_decision
rule: args.final_rate == session.calculated_final_rate
on_deny: BLOCK
```

### Contract 3 — Session Call Cap
```yaml
# Prevent runaway loops — cap total tool calls per pricing session
contract: session_call_limit
scope: session
max_calls: 20
on_deny: BLOCK
```

### Contract 4 — Read-Only Enforcement for Policy Files
```yaml
# Filesystem MCP tool must only read — never write — policy files
contract: policy_readonly
tool: get_pricing_policy
allowed_operations: [read]
on_deny: BLOCK
```

---

## Where It Fits in the Architecture

```
UI Request
  → ADK Orchestrator
      → CustomerInsightAgent
          → [Edictum contract check] ← enforced here, outside model
          → get_customer_signals tool
      → PolicyAgent
          → [Edictum contract check]
          → get_pricing_policy tool
      → PricingDecisionAgent (deterministic — no tool call guardrail needed)
      → ComplianceAgent (deterministic — no tool call guardrail needed)
      → ExplainabilityAgent (LLM only — no tool calls, no guardrail needed)
      → [Edictum contract check]
      → log_pricing_decision tool
  → Response
```

Guardrails only wrap tool calls — not the deterministic pricing logic,
which is already safe by design.

---

## Why This Matters for a Banking Use Case Specifically

In regulated financial services, "the LLM was instructed not to do that"
is not an acceptable audit response. Regulators and risk teams expect:

1. **Deterministic enforcement** — the rule ran or it didn't, provably
2. **Audit trail** — every tool call verdict logged
3. **Scope isolation** — agent can only touch data it was authorised for

Edictum provides all three. System prompts provide none.

Even as a learning project, building the habit of separating
*"what the agent is told"* from *"what the agent is allowed to do"*
is the most important architectural discipline in agentic banking systems.

---

## How to Add It (When Ready)

```bash
pip install edictum
```

```python
# In backend/agent.py — 3 lines added to existing ADK setup
from edictum import Edictum

guard = Edictum.from_yaml("contracts/pricing_agent.yaml")
# wrap tools before passing to ADK agents — see edictum ADK adapter docs
```

Full implementation is out of MVP scope. The contracts YAML above is the
starting point when you return to this.

**Reference:** https://edictum.ai · https://docs.edictum.ai

---

*Document version: 1.0 — Guardrails introduction, no implementation*
