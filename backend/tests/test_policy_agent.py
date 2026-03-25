"""Policy agent logic and filesystem integration."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
from app.agents.policy_agent_logic import (
    apply_pricing_policy_bundle,
    run_policy_load,
)
from app.models.pricing_context import PricingContext


def _sample_pc() -> PricingContext:
    return PricingContext(
        request_id="req-1",
        customer_id="C001",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
    )


def test_apply_bundle_policy_not_found() -> None:
    pc = _sample_pc()
    out = apply_pricing_policy_bundle(
        pc,
        {"error": "missing", "code": "POLICY_NOT_FOUND"},
        duration_ms=3,
    )
    assert out.policy is None
    assert out.base_rate is None
    assert out.policy_error_code == "POLICY_NOT_FOUND"
    assert out.trace[-1]["status"] == "error"


def test_apply_bundle_success() -> None:
    pc = _sample_pc()
    bundle = {
        "found": True,
        "policy": {
            "product": "TD_1Y",
            "tenor_months": 12,
            "base_rate": 4.25,
            "score_tiers": [
                {"min": 0, "max": 19, "tier": "STANDARD", "spread": 0.0},
            ],
            "caps": {
                "max_spread": 0.2,
                "segment_caps": {"STANDARD": 0.05, "PREMIUM": 0.2},
                "product_cap": 0.15,
            },
            "signal_weights": {"has_investment_product": 20},
            "stale_signal_threshold_days": 90,
        },
        "source_file": "pricing_policy_TD_1Y.json",
    }
    out = apply_pricing_policy_bundle(pc, bundle, duration_ms=2)
    assert out.policy is not None
    assert out.policy.product == "TD_1Y"
    assert out.base_rate == Decimal("4.25")
    assert out.policy_error_code is None
    assert out.trace[-1]["status"] == "success"


@pytest.mark.asyncio
async def test_run_policy_load_td_1y_from_config_dir() -> None:
    policy_dir = Path(__file__).resolve().parents[1] / "config"
    pc = _sample_pc()
    out = await run_policy_load(pc, policy_dir=policy_dir)
    assert out.policy is not None
    assert out.policy.tenor_months == 12
    assert out.base_rate == out.policy.base_rate
    assert out.policy_error_code is None
    assert len(out.trace) == 1
    assert out.trace[0]["agent"] == "policy"
