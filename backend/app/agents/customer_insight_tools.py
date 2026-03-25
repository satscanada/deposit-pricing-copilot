"""ADK tool mirroring postgres_mcp ``get_customer_signals``; may merge session state."""

from __future__ import annotations

import time
from datetime import date
from typing import Any

from google.adk.agents import Context

from app.agents.customer_insight_logic import (
    STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
    apply_customer_signals_bundle,
)
from app.db.pool import get_db_pool
from app.db.queries import get_customer_signals_bundle
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


def build_customer_insight_function_tools() -> list:
    """ADK-wrapped tools for orchestrators that register function tools explicitly."""

    from google.adk.tools import FunctionTool

    return [FunctionTool(get_customer_signals)]


async def get_customer_signals(
    customer_id: str,
    tool_context: Context,
) -> dict[str, Any]:
    """Fetch customer + signals from Postgres (PostgreSQL MCP parity).

    If session state contains ``pricing_context`` for the same ``customer_id``,
    updates it with the same staleness rules as :class:`CustomerInsightAgent`.
    """

    pool = await get_db_pool()
    t0 = time.perf_counter()
    bundle = await get_customer_signals_bundle(pool, customer_id)
    duration_ms = int((time.perf_counter() - t0) * 1000)

    if PRICING_CONTEXT_STATE_KEY in tool_context.state:
        raw_pc = tool_context.state[PRICING_CONTEXT_STATE_KEY]
        pc = PricingContext.model_validate(raw_pc)
        if pc.customer_id.strip() == customer_id.strip():
            updated = apply_customer_signals_bundle(
                pc,
                bundle,
                as_of=date.today(),
                stale_signal_threshold_days=STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
                duration_ms=duration_ms,
            )
            tool_context.state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(
                mode="json"
            )

    return bundle
