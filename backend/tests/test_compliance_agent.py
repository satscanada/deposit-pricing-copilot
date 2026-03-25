"""Compliance agent: apply_caps + final_rate."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from app.agents.compliance_agent_logic import run_compliance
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


def test_run_compliance_standard_segment_cap(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="CX", customer_segment="STANDARD", tenure_months=36
    )
    pc = PricingContext(
        request_id="r1",
        customer_id="CX",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
        customer=customer,
        policy=td_policy,
        base_rate=td_policy.base_rate,
        spread_tier="PLATINUM",
        relationship_score=65,
        personalized_spread=Decimal("0.1"),
        decision_error_code=None,
    )
    out = run_compliance(pc)
    assert out.compliance_error_code is None
    assert out.personalized_spread == Decimal("0.05")
    assert "SEGMENT_CAP" in out.caps_applied
    assert out.final_rate == td_policy.base_rate + Decimal("0.05")


def test_run_compliance_blocked_on_decision_error(td_policy: PricingPolicy) -> None:
    customer = Customer(
        customer_id="CX", customer_segment="STANDARD", tenure_months=36
    )
    pc = PricingContext(
        request_id="r1",
        customer_id="CX",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
        customer=customer,
        policy=td_policy,
        base_rate=td_policy.base_rate,
        decision_error_code="MISSING_POLICY",
        personalized_spread=None,
    )
    out = run_compliance(pc)
    assert out.compliance_error_code == "MISSING_POLICY"
    assert out.final_rate is None


def test_decision_then_compliance_matches_compute_pricing_c004(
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
    pc = PricingContext(
        request_id="r1",
        customer_id="C004",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
        customer=customer,
        signals=sig,
        policy=td_policy,
        base_rate=td_policy.base_rate,
    )
    stepped = run_pricing_decision(pc, as_of=date(2026, 3, 20))
    out = run_compliance(stepped)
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
    assert out.final_rate == full.final_rate
    assert out.personalized_spread == full.personalized_spread
    assert out.compliance_error_code is None
