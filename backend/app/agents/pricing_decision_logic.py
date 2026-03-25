"""Pre-compliance pricing: calculator output merged into PricingContext."""

from __future__ import annotations

import time
from datetime import date
from typing import Any

from app.models.pricing import PricingRequest
from app.models.pricing_context import PricingContext
from app.tools.pricing_calculator import compute_pre_compliance_pricing


def _pricing_decision_blocked_code(pc: PricingContext) -> str | None:
    """Return a reason code if scoring must not run."""

    if pc.insight_error_code:
        return pc.insight_error_code
    if pc.policy_error_code:
        return pc.policy_error_code
    if pc.customer is None or pc.signals is None:
        return "MISSING_CUSTOMER_SIGNALS"
    if pc.policy is None:
        return "MISSING_POLICY"
    return None


def run_pricing_decision(
    pc: PricingContext,
    *,
    as_of: date | None = None,
) -> PricingContext:
    """Run defaults + score + tier spread; Compliance Agent applies caps later."""

    block = _pricing_decision_blocked_code(pc)
    base_trace: dict[str, Any] = {
        "agent": "pricing_decision",
        "tools": ["compute_pre_compliance_pricing"],
    }
    if block is not None:
        t0 = time.perf_counter()
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return pc.model_copy(
            update={
                "relationship_score": None,
                "spread_tier": None,
                "personalized_spread": None,
                "score_breakdown": {},
                "reason_codes": [],
                "decision_error_code": block,
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "error",
                        "duration_ms": duration_ms,
                        "reason_codes": [block],
                    },
                ],
            }
        )

    request = PricingRequest(
        customer_id=pc.customer_id,
        product=pc.product,
        tenor_months=pc.tenor_months,
        deposit_amount=pc.deposit_amount,
    )
    customer = pc.customer
    signals = pc.signals
    policy = pc.policy
    assert customer is not None
    assert signals is not None
    assert policy is not None

    t0 = time.perf_counter()
    pre = compute_pre_compliance_pricing(
        customer,
        signals,
        policy,
        request,
        as_of=as_of,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)

    return pc.model_copy(
        update={
            "relationship_score": pre.relationship_score,
            "spread_tier": pre.spread_tier,
            "personalized_spread": pre.tier_spread,
            "score_breakdown": pre.score_breakdown,
            "reason_codes": pre.reason_codes,
            "decision_error_code": None,
            "trace": [
                *pc.trace,
                {
                    **base_trace,
                    "status": "success",
                    "duration_ms": duration_ms,
                    "reason_codes": pre.reason_codes,
                },
            ],
        }
    )


def pricing_decision_tool_payload(pc: PricingContext) -> dict[str, Any]:
    """JSON-friendly summary for ADK tool return value."""

    if pc.decision_error_code:
        return {"ok": False, "code": pc.decision_error_code}
    return {
        "ok": True,
        "relationship_score": pc.relationship_score,
        "spread_tier": pc.spread_tier,
        "tier_spread": str(pc.personalized_spread)
        if pc.personalized_spread is not None
        else None,
        "reason_codes": pc.reason_codes,
    }
