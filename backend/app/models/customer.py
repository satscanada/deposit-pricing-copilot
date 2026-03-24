"""Customer and relationship-signal models (aligned with PostgreSQL schema)."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class Customer(BaseModel):
    """Core customer row from `customers` table."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: str = Field(max_length=64)
    customer_segment: str = Field(default="STANDARD")
    tenure_months: int = Field(default=0, ge=0)
    created_at: datetime | None = None


class CustomerSignals(BaseModel):
    """Relationship signals from `customer_signals` (see docs/use_case_a_v2.md)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    customer_id: str = Field(max_length=64)
    # None = not yet calculated → treat as 0 for scoring; emit BALANCE_UNAVAILABLE (use_case_a_v2).
    avg_monthly_balance: Decimal | None = None
    local_transfer_count: int = Field(default=0, ge=0)
    intl_remittance_count: int = Field(default=0, ge=0)
    salary_credit_count: int = Field(default=0, ge=0)
    product_holding_count: int = Field(default=0, ge=0)
    has_investment_product: bool = False
    signal_freshness_date: date
    updated_at: datetime | None = None
