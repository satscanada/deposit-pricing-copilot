"""API request/response models for pricing (structured contract for Phase 4+)."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PricingRequest(BaseModel):
    """Input to the pricing recommendation flow."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: str = Field(max_length=64)
    product: str
    tenor_months: int = Field(gt=0, le=600)
    deposit_amount: Decimal = Field(gt=0)


class PricingResponse(BaseModel):
    """Structured pricing outcome (audit row + API shape)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: str
    product: str
    tenor_months: int
    deposit_amount: Decimal
    base_rate: Decimal
    relationship_score: int = Field(ge=0, le=100)
    spread_tier: str
    personalized_spread: Decimal
    final_rate: Decimal
    score_breakdown: dict[str, int] | None = None
    reason_codes: list[str] = Field(default_factory=list)
    caps_applied: dict[str, object] | None = None
    explanation: str | None = None
