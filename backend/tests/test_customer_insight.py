"""Customer insight agent logic and DB integration."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import asyncpg
import pytest
from app.agents.customer_insight_logic import (
    STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
    apply_customer_signals_bundle,
    run_customer_insight,
    signals_stale,
)
from app.models.customer import CustomerSignals
from app.models.pricing_context import PricingContext


def _sample_pc() -> PricingContext:
    return PricingContext(
        request_id="req-1",
        customer_id="C001",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
    )


def test_signals_stale_boundary_90_days() -> None:
    as_of = date(2025, 1, 1)
    fresh_enough = CustomerSignals(
        customer_id="C001",
        signal_freshness_date=date(2024, 10, 3),
        avg_monthly_balance=Decimal("5000"),
    )
    assert not signals_stale(
        fresh_enough,
        as_of=as_of,
        stale_signal_threshold_days=90,
    )
    one_day_older = CustomerSignals(
        customer_id="C001",
        signal_freshness_date=date(2024, 10, 2),
        avg_monthly_balance=Decimal("5000"),
    )
    assert signals_stale(
        one_day_older,
        as_of=as_of,
        stale_signal_threshold_days=90,
    )


def test_apply_bundle_customer_not_found() -> None:
    pc = _sample_pc()
    out = apply_customer_signals_bundle(
        pc,
        {"error": "Customer not found.", "code": "CUSTOMER_NOT_FOUND"},
        as_of=date(2025, 1, 1),
        stale_signal_threshold_days=STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
        duration_ms=12,
    )
    assert out.customer is None
    assert out.signals is None
    assert out.insight_error_code == "CUSTOMER_NOT_FOUND"
    assert out.trace[-1]["status"] == "error"
    assert out.trace[-1]["duration_ms"] == 12


def test_apply_bundle_success_and_stale_flag() -> None:
    pc = _sample_pc()
    bundle = {
        "found": True,
        "customer": {
            "customer_id": "C001",
            "customer_segment": "STANDARD",
            "tenure_months": 12,
            "created_at": None,
        },
        "signals": {
            "customer_id": "C001",
            "avg_monthly_balance": "10000.00",
            "local_transfer_count": 0,
            "intl_remittance_count": 0,
            "salary_credit_count": 0,
            "product_holding_count": 1,
            "has_investment_product": False,
            "signal_freshness_date": "2020-01-01",
            "updated_at": None,
        },
    }
    out = apply_customer_signals_bundle(
        pc,
        bundle,
        as_of=date(2025, 1, 1),
        stale_signal_threshold_days=STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
        duration_ms=5,
    )
    assert out.customer is not None
    assert out.signals is not None
    assert out.stale_flags == ["STALE_DATA"]
    assert out.insight_error_code is None
    assert out.trace[-1]["status"] == "success"


async def _pool_or_skip() -> asyncpg.Pool:
    url = "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot"
    try:
        return await asyncpg.create_pool(url, min_size=1, max_size=2, timeout=5)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Postgres not reachable for integration tests: {exc}")


@pytest.mark.asyncio
async def test_run_customer_insight_c001_integration() -> None:
    pool = await _pool_or_skip()
    try:
        pc = _sample_pc()
        out = await run_customer_insight(pc, pool, as_of=date(2025, 6, 1))
        assert out.customer is not None
        assert out.customer.customer_id == "C001"
        assert out.signals is not None
        assert out.insight_error_code is None
        assert len(out.trace) == 1
        assert out.trace[0]["agent"] == "customer_insight"
    finally:
        await pool.close()
