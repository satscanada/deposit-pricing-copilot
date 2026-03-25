"""ADK agent: load customer signals and evaluate freshness (deterministic, no LLM)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import override

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events.event import Event

from app.agents.customer_insight_logic import (
    STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
    run_customer_insight,
)
from app.db.pool import get_db_pool
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


class CustomerInsightAgent(BaseAgent):
    """Load ``pricing_context`` from session state; fetch signals; write back."""

    @override
    async def _run_async_impl(
        self,
        ctx: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if PRICING_CONTEXT_STATE_KEY not in state:
            msg = (
                f"Session state must include {PRICING_CONTEXT_STATE_KEY!r} before "
                "customer_insight runs."
            )
            raise ValueError(msg)

        pc = PricingContext.model_validate(state[PRICING_CONTEXT_STATE_KEY])
        pool = await get_db_pool()
        updated = await run_customer_insight(
            pc,
            pool,
            stale_signal_threshold_days=STALE_SIGNAL_THRESHOLD_DAYS_DEFAULT,
        )
        state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")

        yield Event(
            invocation_id=ctx.invocation_id,
            author=self.name,
            branch=ctx.branch,
        )


def build_customer_insight_agent() -> CustomerInsightAgent:
    """Factory for ADK composition (orchestrator registers as sub-agent)."""

    return CustomerInsightAgent(
        name="customer_insight",
        description=(
            "Fetches customer + relationship signals from PostgreSQL and sets "
            "`stale_flags` when data is older than the policy staleness window "
            "(default 90 days). Does not call an LLM."
        ),
    )
