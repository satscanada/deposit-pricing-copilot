"""Intra-request state for the pricing chain (session_context_architecture)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.customer import Customer, CustomerSignals
from app.models.policy import PricingPolicy

# Session key when mapping PricingContext into ADK session.state
PRICING_CONTEXT_STATE_KEY = "pricing_context"


class PricingContext(BaseModel):
    """Accumulates outputs from each agent in one pricing request."""

    model_config = ConfigDict(str_strip_whitespace=True)

    request_id: str
    customer_id: str
    product: str
    deposit_amount: Decimal
    tenor_months: int

    # CustomerInsightAgent
    customer: Customer | None = None
    signals: CustomerSignals | None = None
    stale_flags: list[str] = Field(default_factory=list)
    insight_error_code: str | None = None

    # PolicyAgent
    policy: PricingPolicy | None = None
    base_rate: Decimal | None = None
    policy_error_code: str | None = None

    # PricingDecisionAgent (personalized_spread = tier spread before Compliance caps)
    relationship_score: int | None = None
    spread_tier: str | None = None
    personalized_spread: Decimal | None = None
    score_breakdown: dict[str, int] = Field(default_factory=dict)
    reason_codes: list[str] = Field(default_factory=list)
    decision_error_code: str | None = None

    # ComplianceAgent (personalized_spread overwritten with capped spread)
    caps_applied: list[str] = Field(default_factory=list)
    final_rate: Decimal | None = None
    compliance_error_code: str | None = None

    # ExplainabilityAgent
    explanation: str | None = None
    next_best_action: str | None = None
    explainability_error_code: str | None = None

    trace: list[dict[str, Any]] = Field(default_factory=list)
