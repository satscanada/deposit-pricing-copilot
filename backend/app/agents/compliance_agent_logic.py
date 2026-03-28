"""Compliance: apply_caps + final_rate (deterministic, no LLM)."""

from __future__ import annotations

import time
from decimal import Decimal
from typing import Any

from app.models.pricing_context import PricingContext
from app.tools.pricing_calculator import apply_caps

_CAP_TRACE_LABELS: dict[str, str] = {
    "max_spread_applied": "MAX_SPREAD_CAP",
    "segment_cap_applied": "SEGMENT_CAP",
    "product_cap_applied": "PRODUCT_CAP",
}


def caps_trace_labels_to_flags(labels: list[str]) -> dict[str, bool]:
    """Map compliance trace labels to ``apply_caps``-style booleans (API / audit)."""

    out = {k: False for k in _CAP_TRACE_LABELS}
    rev = {v: k for k, v in _CAP_TRACE_LABELS.items()}
    for lab in labels:
        key = rev.get(lab)
        if key:
            out[key] = True
    return out


def _caps_dict_to_list(flags: dict[str, bool]) -> list[str]:
    """Stable order for trace and API."""

    order = ("max_spread_applied", "segment_cap_applied", "product_cap_applied")
    return [_CAP_TRACE_LABELS[k] for k in order if flags.get(k)]


def _compliance_blocked_code(pc: PricingContext) -> str | None:
    """Return a code if caps cannot be applied."""

    if pc.decision_error_code:
        return pc.decision_error_code
    if pc.policy is None or pc.customer is None:
        return "MISSING_POLICY_OR_CUSTOMER"
    if pc.personalized_spread is None:
        return "MISSING_TIER_SPREAD"
    base = pc.base_rate if pc.base_rate is not None else pc.policy.base_rate
    if base is None:
        return "MISSING_BASE_RATE"
    return None


def _effective_base_rate(pc: PricingContext) -> Decimal:
    """Prefer context base_rate; fall back to policy."""

    if pc.base_rate is not None:
        return pc.base_rate
    assert pc.policy is not None
    return pc.policy.base_rate


def run_compliance(pc: PricingContext) -> PricingContext:
    """Apply spread caps and set ``final_rate``; always safe to call."""

    block = _compliance_blocked_code(pc)
    base_trace: dict[str, Any] = {
        "agent": "compliance",
        "tools": ["apply_caps"],
    }
    if block is not None:
        t0 = time.perf_counter()
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return pc.model_copy(
            update={
                "final_rate": None,
                "caps_applied": [],
                "compliance_error_code": block,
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

    policy = pc.policy
    customer = pc.customer
    tier_spread = pc.personalized_spread
    assert policy is not None
    assert customer is not None
    assert tier_spread is not None

    t0 = time.perf_counter()
    capped_spread, flags = apply_caps(
        tier_spread,
        customer.customer_segment,
        policy,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)
    base_rt = _effective_base_rate(pc)
    final = base_rt + capped_spread
    cap_labels = _caps_dict_to_list(flags)

    return pc.model_copy(
        update={
            "base_rate": base_rt,
            "personalized_spread": capped_spread,
            "final_rate": final,
            "caps_applied": cap_labels,
            "compliance_error_code": None,
            "trace": [
                *pc.trace,
                {
                    **base_trace,
                    "status": "success",
                    "duration_ms": duration_ms,
                    "reason_codes": cap_labels,
                },
            ],
        }
    )


def compliance_tool_payload(pc: PricingContext) -> dict[str, Any]:
    """JSON-friendly summary for ADK tool return value."""

    if pc.compliance_error_code:
        return {"ok": False, "code": pc.compliance_error_code}
    return {
        "ok": True,
        "personalized_spread": str(pc.personalized_spread)
        if pc.personalized_spread is not None
        else None,
        "final_rate": str(pc.final_rate) if pc.final_rate is not None else None,
        "caps_applied": pc.caps_applied,
    }
