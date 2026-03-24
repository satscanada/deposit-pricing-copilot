"""Pricing policy JSON matches Pydantic models."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from app.models.policy import PricingPolicy


def test_pricing_policy_td_1y_validates() -> None:
    path = Path(__file__).resolve().parents[1] / "config" / "pricing_policy_TD_1Y.json"
    raw = path.read_text(encoding="utf-8")
    policy = PricingPolicy.model_validate_json(raw)
    assert policy.product == "TD_1Y"
    assert policy.tenor_months == 12
    assert len(policy.score_tiers) == 5
    assert policy.caps.segment_caps["STANDARD"] == Decimal("0.05")
