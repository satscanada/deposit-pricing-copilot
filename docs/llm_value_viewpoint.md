# Why LLM? — A Grounded Viewpoint for the Deposit Pricing Copilot

> **Audience:** Developer / architect evaluating whether LLM adds genuine value
> or is being used for its own sake.
>
> **Short answer:** Your skepticism is valid. The pricing engine itself must be
> deterministic and rule-based. The LLM earns its place in exactly three spots —
> and nowhere else.

---

## Start With the Honest Critique

> *"This is just rule-based execution on functional data. Why do we need an LLM?"*

This is a legitimate and important question. Let's answer it precisely.

**The critique is correct for the core pricing calculation.**

```
Score = Σ (signal weight if condition met)
Tier  = score band lookup
Spread = tier → spread mapping
Rate  = base_rate + spread
Caps  = min(spread, applicable_cap)
```

Every one of these steps is deterministic, auditable, and should never involve
an LLM. Introducing one here would be architecturally wrong — it adds
non-determinism to a regulated financial calculation, makes the system
untestable, and creates regulatory exposure.

**The critique is also correct as a forcing function.**
If you cannot clearly state *which specific problem the LLM solves*, you should
remove it. "AI-powered" is not a justification.

So let's be specific.

---

## The Three Places LLM Adds Genuine Value

### 1. Unstructured Input → Structured Intent

**The rule engine requires clean, structured inputs.**
The real world does not provide them.

A structured API call:
```json
{ "customer_id": "C123", "product": "TD_1Y", "amount": 100000, "tenor": 12 }
```

A real relationship manager in a client call:
> *"What can I offer Rajesh? He's thinking of moving his salary here,
> already has a personal loan with us, and mentioned his brother banks
> with a competitor who gave him 4.5%."*

The rule engine cannot parse that sentence. The LLM can:
- Extract `customer_id` from name lookup context
- Identify relevant product (TD, likely 1Y based on competitive context)
- Flag the salary credit as a pending signal (not yet in DB)
- Recognise the competitive rate as a negotiation anchor
- Ask one clarifying question for what's missing

**Without this layer, the copilot is only usable by someone who already
knows the API schema.** That's a developer tool, not an RM copilot.

---

### 2. Reason Codes → Human Explanation

**The pricing engine produces this:**
```json
{
  "relationship_score": 65,
  "spread_tier": "PLATINUM",
  "reason_codes": ["HIGH_BALANCE", "MULTI_PRODUCT", "ACTIVE_REMITTANCE"],
  "caps_applied": ["product_cap_TD_1Y"]
}
```

This is correct. It is also completely unusable in a client conversation.

**A relationship manager needs this:**
> *"Rajesh qualifies for our Platinum rate because he maintains a strong
> average balance and actively uses us for both investments and international
> transfers. This is exactly the customer profile our pricing is designed
> to reward and retain. The rate reflects his full relationship value —
> not just the deposit he's placing today."*

That paragraph is what a RM says to a client across a desk. It converts
a pricing output into a retention conversation. The LLM generates it from
the structured output — the rule engine cannot.

**This is also a compliance benefit.** The explanation is derived from
auditable inputs (reason codes + tier), not hallucinated. The LLM is not
making the decision — it is narrating a decision the deterministic engine
already made. That distinction matters to regulators.

---

### 3. Next Best Action — Gap Analysis + Context

**The NBA is not a lookup table.**

Consider two customers who both receive PLATINUM tier:

| Customer | Score | Missing signals | NBA |
|---|---|---|---|
| C004 | 65 | has_investment_product (20pts) | "Cross-sell investment — moves to ELITE at renewal" |
| C007 | 62 | salary_credit (10pts) + remittance (10pts) | "Consolidate salary account — captures 2 signals at once" |

The NBA requires:
- Understanding which signals are *absent* (not just which are present)
- Knowing the point value of each absent signal
- Knowing the gap to the next tier
- Knowing what product actions close that gap
- Ranking actions by commercial impact

A rule engine could produce a decision tree for this. But it would be a
very large, brittle decision tree maintained by hand. The LLM reasons over
the structured score breakdown and generates a contextually relevant suggestion
without needing that tree to be explicitly programmed.

Crucially: the NBA is advisory, not transactional. It does not affect the rate.
This is exactly the right place for LLM judgment — where the cost of being
slightly wrong is a missed upsell opportunity, not a mis-priced contract.

---

## Where LLM Must NOT Be Used

This is as important as where it should be used.

| Component | LLM? | Why Not |
|---|---|---|
| Signal scoring | ❌ Never | Non-deterministic, untestable, unauditable |
| Tier mapping | ❌ Never | Must match policy config exactly |
| Cap application | ❌ Never | Regulatory guardrail — must be deterministic |
| DB queries | ❌ Never | SQL must be explicit and parameterised |
| Audit logging | ❌ Never | Immutable record — no interpretation |
| Rate calculation | ❌ Never | The number must be reproducible |

**The rule of thumb:** If the output of this step goes into the final rate
or into a compliance-relevant record, it must not touch an LLM.

---

## The Right Mental Model

Think of this system in three layers:

```
┌─────────────────────────────────────────────────────┐
│  LAYER 1: LANGUAGE LAYER (LLM)                      │
│  Input parsing · Explanation · NBA suggestion       │
│  → Converts between human language and structure    │
├─────────────────────────────────────────────────────┤
│  LAYER 2: ORCHESTRATION LAYER (LLM + routing)       │
│  Agent coordination · Error handling · Flow control │
│  → Decides what to call and in what order           │
├─────────────────────────────────────────────────────┤
│  LAYER 3: CALCULATION LAYER (deterministic only)    │
│  Scoring · Tier mapping · Cap application · Audit   │
│  → Pure functions, fully testable, no LLM           │
└─────────────────────────────────────────────────────┘
```

The LLM lives in Layers 1 and 2. It never touches Layer 3.
The rule engine *is* Layer 3.

This is not "AI replacing rules." It is AI making rules usable by humans.

---

## Quantifying the Benefit

| Without LLM | With LLM |
|---|---|
| RM must know customer ID, product code, tenor | RM asks in natural language |
| Output is JSON with reason codes | Output is a client-ready explanation |
| NBA requires a manual lookup in a separate system | NBA surfaces inline with context |
| System is a developer API | System is an RM copilot |

The pricing accuracy is identical in both cases.
The adoption rate is not.

A system that produces the right answer but requires the user to be a
developer to use it will not be used. The LLM is the usability layer —
and in enterprise software, usability is often the difference between
a tool that changes behaviour and one that sits unused.

---

## Verdict

| Question | Answer |
|---|---|
| Is the pricing engine rule-based? | Yes, and it must stay that way |
| Does LLM improve the pricing calculation? | No, and it should not touch it |
| Does LLM add value to this system? | Yes — in input parsing, explanation, and NBA |
| Could you build this without an LLM? | Yes — as a developer API with JSON output |
| Would RMs adopt that version? | Unlikely |
| Is the LLM justified? | Yes, in exactly three bounded places |

The honest position: this is a **rule-based pricing engine with an LLM
interface layer**. That framing is more accurate than calling it an
"AI pricing system" — and it should inform every architectural decision.
If a feature requires putting the LLM into Layer 3, that feature is wrong.

---

*Document version: 1.0 — Created as part of Deposit Pricing Copilot architecture review*
