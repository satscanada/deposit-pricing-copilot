"""Pricing decision agent logic (pre-compliance calculator path)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from app.agents.pricing_decision_logic import run_pricing_decision
from app.models.customer import Customer, CustomerSignals
from app.models.policy import PricingPolicy
from app.models.pricing import PricingRequest
from app.models.pricing_context import PricingContext
from app.tools.pricing_calculator import compute_pricing


@pytest.fixture
def td_policy() -> PricingPolicy:
    path = Path(__file__).resolve().parents[1] / "config" / "pricing_policy_TD_1Y.json"
    return PricingPolicy.model_validate_json(path.read_text(encoding="utf-8"))


def _base_context() -> PricingContext:
    return PricingContext(
        request_id="r1",
        customer_id="C004",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
    )


def _fresh_signals(customer_id: str, **kwargs: object) -> CustomerSignals:
    base = {
        "customer_id": customer_id,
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


def test_run_pricing_decision_blocked_insight_error() -> None:
    pc = _base_context().model_copy(
        update={"insight_error_code": "CUSTOMER_NOT_FOUND"}
    )
    out = run_pricing_decision(pc, as_of=date(2026, 3, 20))
    assert out.decision_error_code == "CUSTOMER_NOT_FOUND"
    assert out.relationship_score is None
    assert out.trace[-1]["status"] == "error"


def test_run_pricing_decision_blocked_policy_error(
    td_policy: PricingPolicy,
) -> None:
    customer = Customer(
        customer_id="C004", customer_segment="PREMIUM", tenure_months=48
    )
    sig = _fresh_signals(
        "C004",
        avg_monthly_balance=Decimal("150000"),
        product_holding_count=4,
        has_investment_product=True,
    )
    pc = _base_context().model_copy(
        update={
            "customer": customer,
            "signals": sig,
            "policy": td_policy,
            "base_rate": td_policy.base_rate,
            "policy_error_code": "POLICY_NOT_FOUND",
        }
    )
    out = run_pricing_decision(pc, as_of=date(2026, 3, 20))
    assert out.decision_error_code == "POLICY_NOT_FOUND"


def test_run_pricing_decision_matches_compute_pre_compliance(
    td_policy: PricingPolicy,
) -> None:
    customer = Customer(
        customer_id="C004", customer_segment="PREMIUM", tenure_months=48
    )
    sig = _fresh_signals(
        "C004",
        avg_monthly_balance=Decimal("150000"),
        product_holding_count=4,
        has_investment_product=True,
    )
    pc = _base_context().model_copy(
        update={
            "customer": customer,
            "signals": sig,
            "policy": td_policy,
            "base_rate": td_policy.base_rate,
        }
    )
    out = run_pricing_decision(pc, as_of=date(2026, 3, 20))
    assert out.decision_error_code is None
    assert out.relationship_score == 75
    assert out.spread_tier == "PLATINUM"
    assert out.personalized_spread == Decimal("0.1")

    full = compute_pricing(
        customer,
        sig,
        td_policy,
        PricingRequest(
            customer_id="C004",
            product="TD_1Y",
            tenor_months=12,
            deposit_amount=Decimal("10000"),
        ),
        as_of=date(2026, 3, 20),
    )
    assert full.relationship_score == out.relationship_score
    assert full.spread_tier == out.spread_tier
    assert full.personalized_spread <= out.personalized_spread
