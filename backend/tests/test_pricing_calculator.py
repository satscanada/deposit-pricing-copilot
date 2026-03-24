"""Unit tests for deterministic pricing (no DB)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from app.models.customer import Customer, CustomerSignals
from app.models.policy import Caps, PricingPolicy, ScoreTier
from app.models.pricing import PricingRequest
from app.tools.pricing_calculator import (
    apply_caps,
    calculate_score,
    compute_pricing,
    handle_defaults,
    map_score_to_tier,
)


@pytest.fixture
def td_policy() -> PricingPolicy:
    path = Path(__file__).resolve().parents[1] / "config" / "pricing_policy_TD_1Y.json"
    return PricingPolicy.model_validate_json(path.read_text(encoding="utf-8"))


def _request(customer_id: str = "CX") -> PricingRequest:
    return PricingRequest(
        customer_id=customer_id,
        product="TD_1Y",
        tenor_months=12,
        deposit_amount=Decimal("10000"),
    )


def _fresh_signals(**kwargs: object) -> CustomerSignals:
    base = {
        "customer_id": "CX",
        "avg_monthly_balance": Decimal("0"),
        "local_transfer_count": 0,
        "intl_remittance_count": 0,
        "salary_credit_count": 0,
        "product_holding_count": 0,
        "has_investment_product": False,
        "signal_freshness_date": date(2026, 3, 1),
    }
    base.update(kwargs)
    return CustomerSignals.model_validate(base)


@pytest.mark.parametrize(
    ("score", "tier", "spread"),
    [
        (0, "STANDARD", Decimal("0")),
        (19, "STANDARD", Decimal("0")),
        (20, "SILVER", Decimal("0.03")),
        (39, "SILVER", Decimal("0.03")),
        (40, "GOLD", Decimal("0.06")),
        (59, "GOLD", Decimal("0.06")),
        (60, "PLATINUM", Decimal("0.1")),
        (79, "PLATINUM", Decimal("0.1")),
        (80, "ELITE", Decimal("0.15")),
        (100, "ELITE", Decimal("0.15")),
    ],
)
def test_map_score_to_tier_boundaries(
    td_policy: PricingPolicy,
    score: int,
    tier: str,
    spread: Decimal,
) -> None:
    got_tier, got_spread = map_score_to_tier(score, td_policy)
    assert got_tier == tier
    assert got_spread == spread


def test_apply_caps_standard_segment_hits_segment_cap(td_policy: PricingPolicy) -> None:
    raw = Decimal("0.10")
    capped, flags = apply_caps(raw, "STANDARD", td_policy)
    assert capped == Decimal("0.05")
    assert flags["segment_cap_applied"] is True
    assert flags["max_spread_applied"] is False


def test_apply_caps_max_spread(td_policy: PricingPolicy) -> None:
    policy = td_policy.model_copy(
        update={
            "caps": Caps(
                max_spread=Decimal("0.08"),
                segment_caps=td_policy.caps.segment_caps,
                product_cap=Decimal("0.20"),
            )
        }
    )
    capped, flags = apply_caps(Decimal("0.15"), "PREMIUM", policy)
    assert capped == Decimal("0.08")
    assert flags["max_spread_applied"] is True


def test_apply_caps_product_cap() -> None:
    policy = PricingPolicy(
        product="TD_1Y",
        tenor_months=12,
        base_rate=Decimal("4"),
        score_tiers=[
            ScoreTier(min=0, max=100, tier="ELITE", spread=Decimal("0.18")),
        ],
        caps=Caps(
            max_spread=Decimal("0.25"),
            segment_caps={"PREMIUM": Decimal("0.25")},
            product_cap=Decimal("0.15"),
        ),
        signal_weights={"x": 1},
        stale_signal_threshold_days=90,
    )
    capped, flags = apply_caps(Decimal("0.18"), "PREMIUM", policy)
    assert capped == Decimal("0.15")
    assert flags["product_cap_applied"] is True


def test_handle_defaults_insufficient_history(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C001", customer_segment="STANDARD", tenure_months=1
    )
    sig = _fresh_signals()
    r = handle_defaults(customer, sig, td_policy, as_of=date(2026, 3, 20))
    assert r.insufficient_history is True
    assert "INSUFFICIENT_HISTORY" in r.reason_codes


def test_handle_defaults_stale(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C003", customer_segment="STANDARD", tenure_months=36
    )
    sig = _fresh_signals(signal_freshness_date=date(2024, 1, 1))
    r = handle_defaults(customer, sig, td_policy, as_of=date(2026, 3, 20))
    assert r.stale_signals is True
    assert "STALE_DATA" in r.reason_codes


def test_handle_defaults_balance_unavailable(td_policy: PricingPolicy) -> None:
    customer = Customer(customer_id="CX", customer_segment="STANDARD", tenure_months=12)
    sig = _fresh_signals(avg_monthly_balance=None)
    r = handle_defaults(customer, sig, td_policy, as_of=date(2026, 3, 20))
    assert r.balance_unavailable is True
    assert "BALANCE_UNAVAILABLE" in r.reason_codes


def test_stale_forces_zero_score_no_positive_reasons(td_policy: PricingPolicy) -> None:
    customer = Customer(customer_id="CX", customer_segment="STANDARD", tenure_months=36)
    sig = _fresh_signals(
        signal_freshness_date=date(2024, 1, 1),
        avg_monthly_balance=Decimal("200000"),
        has_investment_product=True,
    )
    out = compute_pricing(customer, sig, td_policy, _request(), as_of=date(2026, 3, 20))
    assert out.relationship_score == 0
    assert out.spread_tier == "STANDARD"
    assert "STALE_DATA" in out.reason_codes
    assert "HIGH_BALANCE" not in out.reason_codes


def test_persona_c001_insufficient_history(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C001", customer_segment="STANDARD", tenure_months=1
    )
    sig = _fresh_signals(customer_id="C001")
    out = compute_pricing(
        customer, sig, td_policy, _request("C001"), as_of=date(2026, 3, 20)
    )
    assert out.relationship_score == 0
    assert out.personalized_spread == Decimal("0")
    assert "INSUFFICIENT_HISTORY" in out.reason_codes


def test_persona_c002_silver(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C002", customer_segment="STANDARD", tenure_months=18
    )
    sig = _fresh_signals(
        customer_id="C002",
        avg_monthly_balance=Decimal("50000"),
        intl_remittance_count=2,
        salary_credit_count=3,
    )
    out = compute_pricing(
        customer, sig, td_policy, _request("C002"), as_of=date(2026, 3, 20)
    )
    assert out.relationship_score == 20
    assert out.spread_tier == "SILVER"


def test_persona_c003_gold(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C003", customer_segment="STANDARD", tenure_months=36
    )
    sig = _fresh_signals(
        customer_id="C003",
        avg_monthly_balance=Decimal("80000"),
        product_holding_count=3,
        intl_remittance_count=2,
        salary_credit_count=3,
        local_transfer_count=10,
    )
    out = compute_pricing(
        customer, sig, td_policy, _request("C003"), as_of=date(2026, 3, 20)
    )
    assert out.relationship_score == 45
    assert out.spread_tier == "GOLD"


def test_persona_c004_platinum(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C004", customer_segment="PREMIUM", tenure_months=48
    )
    sig = _fresh_signals(
        customer_id="C004",
        avg_monthly_balance=Decimal("150000"),
        product_holding_count=4,
        has_investment_product=True,
    )
    out = compute_pricing(
        customer, sig, td_policy, _request("C004"), as_of=date(2026, 3, 20)
    )
    assert out.relationship_score == 75
    assert out.spread_tier == "PLATINUM"


def test_persona_c005_elite(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="C005", customer_segment="PREMIUM", tenure_months=72
    )
    sig = _fresh_signals(
        customer_id="C005",
        avg_monthly_balance=Decimal("250000"),
        product_holding_count=5,
        has_investment_product=True,
        intl_remittance_count=3,
        salary_credit_count=4,
        local_transfer_count=12,
    )
    out = compute_pricing(
        customer, sig, td_policy, _request("C005"), as_of=date(2026, 3, 20)
    )
    assert out.relationship_score == 100
    assert out.spread_tier == "ELITE"
    assert out.final_rate == Decimal("4.40")


def test_balance_unavailable_suppresses_high_balance_points(
    td_policy: PricingPolicy,
) -> None:
    customer = Customer(customer_id="CX", customer_segment="STANDARD", tenure_months=24)
    sig = _fresh_signals(avg_monthly_balance=None, product_holding_count=3)
    out = compute_pricing(customer, sig, td_policy, _request(), as_of=date(2026, 3, 20))
    assert "BALANCE_UNAVAILABLE" in out.reason_codes
    assert out.score_breakdown is not None
    assert out.score_breakdown["avg_monthly_balance_gte_100k"] == 0
    assert out.score_breakdown["product_holding_count_gte_3"] == 15


def test_calculate_score_respects_weight_keys_only() -> None:
    policy = PricingPolicy(
        product="X",
        tenor_months=12,
        base_rate=Decimal("1"),
        score_tiers=[ScoreTier(min=0, max=100, tier="T", spread=Decimal("0"))],
        caps=Caps(
            max_spread=Decimal("1"),
            segment_caps={"STANDARD": Decimal("1")},
            product_cap=Decimal("1"),
        ),
        signal_weights={"avg_monthly_balance_gte_100k": 30},
        stale_signal_threshold_days=90,
    )
    customer = Customer(customer_id="Z", customer_segment="STANDARD", tenure_months=12)
    sig = _fresh_signals(avg_monthly_balance=Decimal("150000"))
    defaults = handle_defaults(customer, sig, policy, as_of=date(2026, 3, 1))
    score, bd = calculate_score(customer, sig, policy, defaults)
    assert score == 30
    assert bd == {"avg_monthly_balance_gte_100k": 30}
