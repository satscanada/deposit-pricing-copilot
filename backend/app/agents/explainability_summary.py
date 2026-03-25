"""Compact pricing summary for Explainability LLM calls (~500 token budget)."""

from __future__ import annotations

from app.models.pricing_context import PricingContext


def pricing_context_summary_for_llm(pc: PricingContext) -> str:
    """Structured text only — no raw DB rows or full policy JSON."""

    lines: list[str] = [
        f"request_id: {pc.request_id}",
        f"customer_id: {pc.customer_id}",
        f"product: {pc.product} tenor_months: {pc.tenor_months}",
        f"deposit_amount: {pc.deposit_amount}",
    ]
    if pc.customer is not None:
        lines.append(f"customer_segment: {pc.customer.customer_segment}")
        lines.append(f"tenure_months: {pc.customer.tenure_months}")
    if pc.insight_error_code:
        lines.append(f"insight_error_code: {pc.insight_error_code}")
    if pc.policy_error_code:
        lines.append(f"policy_error_code: {pc.policy_error_code}")
    if pc.decision_error_code:
        lines.append(f"decision_error_code: {pc.decision_error_code}")
    if pc.compliance_error_code:
        lines.append(f"compliance_error_code: {pc.compliance_error_code}")
    if pc.stale_flags:
        lines.append(f"stale_flags: {pc.stale_flags}")
    if pc.relationship_score is not None:
        lines.append(f"relationship_score: {pc.relationship_score}")
    if pc.spread_tier:
        lines.append(f"spread_tier: {pc.spread_tier}")
    if pc.base_rate is not None:
        lines.append(f"base_rate: {pc.base_rate}")
    if pc.personalized_spread is not None:
        lines.append(f"personalized_spread_after_caps: {pc.personalized_spread}")
    if pc.final_rate is not None:
        lines.append(f"final_rate: {pc.final_rate}")
    if pc.caps_applied:
        lines.append(f"caps_applied: {pc.caps_applied}")
    if pc.reason_codes:
        lines.append(f"reason_codes: {pc.reason_codes}")
    bd = {k: v for k, v in pc.score_breakdown.items() if v}
    if bd:
        lines.append(f"score_breakdown_nonzero: {bd}")
    return "\n".join(lines)


def llm_not_configured_message() -> tuple[str, str]:
    """Fallback copy when LiteLLM env is not set."""

    return (
        "Narrative was not generated: LiteLLM is not configured. "
        "Set LITELLM_BASE_URL, LITELLM_API_KEY, and LLM_MODEL in the environment.",
        "Configure the LiteLLM proxy and model id, then retry this pricing request.",
    )
