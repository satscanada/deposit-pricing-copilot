"""Pricing policy loaded from JSON (e.g. config/pricing_policy_TD_1Y.json)."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ScoreTier(BaseModel):
    """Score band mapped to a named tier and spread."""

    model_config = ConfigDict(extra="forbid")

    min: int = Field(ge=0, le=100)
    max: int = Field(ge=0, le=100)
    tier: str
    spread: Decimal


class Caps(BaseModel):
    """Spread caps applied after tier mapping (Compliance Agent)."""

    model_config = ConfigDict(extra="forbid")

    max_spread: Decimal
    segment_caps: dict[str, Decimal]
    product_cap: Decimal


class PricingPolicy(BaseModel):
    """Full policy document for a product + tenor."""

    model_config = ConfigDict(extra="forbid")

    product: str
    tenor_months: int = Field(gt=0)
    base_rate: Decimal
    score_tiers: list[ScoreTier]
    caps: Caps
    signal_weights: dict[str, int]
    stale_signal_threshold_days: int = Field(default=90, gt=0)
