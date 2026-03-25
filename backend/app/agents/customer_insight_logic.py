"""Deterministic customer insight: DB bundle → PricingContext + staleness (no LLM)."""

from __future__ import annotations

import time
from datetime import date
from typing import Any

import asyncpg

from app.db.queries import get_customer_signals_bundle
from app.models.customer import Customer, CustomerSignals
from app.models.pricing_context import PricingContext

# Keep aligned with `PricingPolicy.stale_signal_threshold_days` default and policy JSON.
STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT = 90


def signals_stale(
    signals: CustomerSignals,
    *,
    as_of: date,
    stale_signal_threshold_days: int,
) -> bool:
    """True if freshness is strictly older than ``stale_signal_threshold_days``."""

    age_days = (as_of - signals.signal_freshness_date).days
    return age_days > stale_signal_threshold_days


def apply_customer_signals_bundle(
    pc: PricingContext,
    bundle: dict[str, Any],
    *,
    as_of: date,
    stale_signal_threshold_days: int,
    duration_ms: int,
) -> PricingContext:
    """Merge get_customer_signals_bundle result into context and append trace."""

    base_trace: dict[str, Any] = {
        "agent": "customer_insight",
        "mcp_calls": ["get_customer_signals"],
        "duration_ms": duration_ms,
    }
    if not bundle.get("found"):
        code = str(bundle.get("code") or "CUSTOMER_NOT_FOUND")
        return pc.model_copy(
            update={
                "customer": None,
                "signals": None,
                "stale_flags": [],
                "insight_error_code": code,
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "error",
                        "reason_codes": [code],
                    },
                ],
            }
        )

    customer = Customer.model_validate(bundle["customer"])
    signals = CustomerSignals.model_validate(bundle["signals"])
    stale = signals_stale(
        signals,
        as_of=as_of,
        stale_signal_threshold_days=stale_signal_threshold_days,
    )
    stale_flags = ["STALE_DATA"] if stale else []
    return pc.model_copy(
        update={
            "customer": customer,
            "signals": signals,
            "stale_flags": stale_flags,
            "insight_error_code": None,
            "trace": [
                *pc.trace,
                {
                    **base_trace,
                    "status": "success",
                    "reason_codes": stale_flags,
                },
            ],
        }
    )


async def run_customer_insight(
    pc: PricingContext,
    pool: asyncpg.Pool,
    *,
    as_of: date | None = None,
    stale_signal_threshold_days: int = STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
) -> PricingContext:
    """Load signals for `pc.customer_id` and return updated PricingContext."""

    as_of_date = as_of or date.today()
    t0 = time.perf_counter()
    bundle = await get_customer_signals_bundle(pool, pc.customer_id)
    duration_ms = int((time.perf_counter() - t0) * 1000)
    return apply_customer_signals_bundle(
        pc,
        bundle,
        as_of=as_of_date,
        stale_signal_threshold_days=stale_signal_threshold_days,
        duration_ms=duration_ms,
    )
