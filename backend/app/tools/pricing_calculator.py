"""Deterministic TD pricing: score, tier, spread, caps, reason codes (use_case_a_v2)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.models.customer import Customer, CustomerSignals
from app.models.policy import PricingPolicy
from app.models.pricing import PricingRequest, PricingResponse

# Account younger than this (months) gets score 0 per spec "Data Gaps and Defaults".
_INSUFFICIENT_HISTORY_TENURE_MONTHS = 3

_BALANCE_HIGH_THRESHOLD = Decimal("100000")


@dataclass(frozen=True)
class DefaultHandlingResult:
    """Outcome of stale/missing/tenure checks before scoring."""

    insufficient_history: bool
    stale_signals: bool
    balance_unavailable: bool
    reason_codes: tuple[str, ...]


@dataclass(frozen=True)
class PreCompliancePricing:
    """Score and tier spread before Compliance applies caps."""

    relationship_score: int
    spread_tier: str
    tier_spread: Decimal
    score_breakdown: dict[str, int]
    reason_codes: list[str]


def _signal_age_days(freshness: date, as_of: date) -> int:
    """Days since signal_freshness_date (negative if freshness is in the future)."""

    return (as_of - freshness).days


def handle_defaults(
    customer: Customer,
    signals: CustomerSignals,
    policy: PricingPolicy,
    *,
    as_of: date,
) -> DefaultHandlingResult:
    """Apply tenure, staleness, balance rules; collect default reason codes."""

    reasons: list[str] = []
    insufficient = customer.tenure_months < _INSUFFICIENT_HISTORY_TENURE_MONTHS
    if insufficient:
        reasons.append("INSUFFICIENT_HISTORY")

    age = _signal_age_days(signals.signal_freshness_date, as_of)
    stale = age > policy.stale_signal_threshold_days
    if stale:
        reasons.append("STALE_DATA")

    balance_unavailable = signals.avg_monthly_balance is None
    if balance_unavailable:
        reasons.append("BALANCE_UNAVAILABLE")

    return DefaultHandlingResult(
        insufficient_history=insufficient,
        stale_signals=stale,
        balance_unavailable=balance_unavailable,
        reason_codes=tuple(reasons),
    )


def _effective_balance(signals: CustomerSignals) -> Decimal:
    return (
        signals.avg_monthly_balance
        if signals.avg_monthly_balance is not None
        else Decimal("0")
    )


def calculate_score(
    customer: Customer,
    signals: CustomerSignals,
    policy: PricingPolicy,
    defaults: DefaultHandlingResult,
) -> tuple[int, dict[str, int]]:
    """Weighted relationship score (0–100) and per-signal point map (policy keys)."""

    weights = policy.signal_weights
    breakdown: dict[str, int] = {k: 0 for k in weights}

    if defaults.insufficient_history or defaults.stale_signals:
        return 0, breakdown

    bal = _effective_balance(signals)

    if bal >= _BALANCE_HIGH_THRESHOLD:
        breakdown["avg_monthly_balance_gte_100k"] = weights.get(
            "avg_monthly_balance_gte_100k", 0
        )
    if signals.has_investment_product:
        breakdown["has_investment_product"] = weights.get("has_investment_product", 0)
    if signals.product_holding_count >= 3:
        breakdown["product_holding_count_gte_3"] = weights.get(
            "product_holding_count_gte_3", 0
        )
    if signals.intl_remittance_count >= 2:
        breakdown["intl_remittance_count_gte_2"] = weights.get(
            "intl_remittance_count_gte_2", 0
        )
    if signals.salary_credit_count >= 3:
        breakdown["salary_credit_count_gte_3"] = weights.get(
            "salary_credit_count_gte_3", 0
        )
    if signals.local_transfer_count >= 10:
        breakdown["local_transfer_count_gte_10"] = weights.get(
            "local_transfer_count_gte_10", 0
        )
    if customer.tenure_months > 24:
        breakdown["tenure_months_gt_24"] = weights.get("tenure_months_gt_24", 0)
    if customer.customer_segment.strip().upper() == "PREMIUM":
        breakdown["segment_premium"] = weights.get("segment_premium", 0)

    total = min(100, sum(breakdown.values()))
    return total, breakdown


def map_score_to_tier(score: int, policy: PricingPolicy) -> tuple[str, Decimal]:
    """Map integer score to configured tier name and raw spread (before caps)."""

    for band in policy.score_tiers:
        if band.min <= score <= band.max:
            return band.tier, band.spread
    # Config should cover 0–100; fail closed to lowest tier.
    first = policy.score_tiers[0]
    return first.tier, first.spread


def apply_caps(
    spread: Decimal,
    customer_segment: str,
    policy: PricingPolicy,
) -> tuple[Decimal, dict[str, bool]]:
    """Apply max_spread, segment cap, and product cap (minimum of all)."""

    caps = policy.caps
    segment_key = customer_segment.strip().upper()
    segment_limit = caps.segment_caps.get(segment_key, caps.max_spread)

    after_max = min(spread, caps.max_spread)
    after_segment = min(after_max, segment_limit)
    after_product = min(after_segment, caps.product_cap)

    applied = {
        "max_spread_applied": after_max < spread,
        "segment_cap_applied": after_segment < after_max,
        "product_cap_applied": after_product < after_segment,
    }
    return after_product, applied


def _positive_signal_reason_codes(breakdown: dict[str, int]) -> list[str]:
    """Reason tokens for signals that contributed points (use_case example style)."""

    codes: list[str] = []
    if breakdown.get("avg_monthly_balance_gte_100k", 0) > 0:
        codes.append("HIGH_BALANCE")
    if breakdown.get("has_investment_product", 0) > 0:
        codes.append("HAS_INVESTMENT_PRODUCT")
    if breakdown.get("product_holding_count_gte_3", 0) > 0:
        codes.append("MULTI_PRODUCT")
    if breakdown.get("intl_remittance_count_gte_2", 0) > 0:
        codes.append("ACTIVE_REMITTANCE")
    if breakdown.get("salary_credit_count_gte_3", 0) > 0:
        codes.append("ACTIVE_SALARY_CREDITS")
    if breakdown.get("local_transfer_count_gte_10", 0) > 0:
        codes.append("ACTIVE_LOCAL_TRANSFERS")
    if breakdown.get("tenure_months_gt_24", 0) > 0:
        codes.append("LONG_TENURE")
    if breakdown.get("segment_premium", 0) > 0:
        codes.append("PREMIUM_SEGMENT")
    return codes


def compute_pre_compliance_pricing(
    customer: Customer,
    signals: CustomerSignals,
    policy: PricingPolicy,
    request: PricingRequest,
    *,
    as_of: date | None = None,
) -> PreCompliancePricing:
    """Defaults → score → tier spread; caps and final rate are Compliance Agent."""

    pricing_date = as_of if as_of is not None else date.today()
    defaults = handle_defaults(customer, signals, policy, as_of=pricing_date)
    score, breakdown = calculate_score(customer, signals, policy, defaults)
    tier, raw_spread = map_score_to_tier(score, policy)

    reason_codes = list(defaults.reason_codes)
    if not defaults.insufficient_history and not defaults.stale_signals:
        reason_codes.extend(_positive_signal_reason_codes(breakdown))

    return PreCompliancePricing(
        relationship_score=score,
        spread_tier=tier,
        tier_spread=raw_spread,
        score_breakdown=breakdown,
        reason_codes=reason_codes,
    )


def compute_pricing(
    customer: Customer,
    signals: CustomerSignals,
    policy: PricingPolicy,
    request: PricingRequest,
    *,
    as_of: date | None = None,
) -> PricingResponse:
    """Run defaults → score → tier → caps; return structured `PricingResponse`."""

    pre = compute_pre_compliance_pricing(
        customer, signals, policy, request, as_of=as_of
    )
    capped_spread, caps_applied = apply_caps(
        pre.tier_spread, customer.customer_segment, policy
    )
    # PricingResponse expects dict[str, object]; bool values are valid objects,
    # but dict is invariant, so convert to the wider value type explicitly.
    caps_applied_obj: dict[str, object] = dict(caps_applied)

    final_rate = policy.base_rate + capped_spread

    return PricingResponse(
        customer_id=request.customer_id,
        product=request.product,
        tenor_months=request.tenor_months,
        deposit_amount=request.deposit_amount,
        base_rate=policy.base_rate,
        relationship_score=pre.relationship_score,
        spread_tier=pre.spread_tier,
        personalized_spread=capped_spread,
        final_rate=final_rate,
        score_breakdown=pre.score_breakdown,
        reason_codes=pre.reason_codes,
        caps_applied=caps_applied_obj,
        explanation=None,
    )
