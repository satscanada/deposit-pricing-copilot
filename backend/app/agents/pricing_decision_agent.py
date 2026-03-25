"""ADK agent: score + tier spread via pricing calculator (deterministic, no LLM)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import override

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events.event import Event

from app.agents.pricing_decision_logic import run_pricing_decision
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


class PricingDecisionAgent(BaseAgent):
    """Reads ``pricing_context``; runs pre-compliance pricing; writes back."""

    @override
    async def _run_async_impl(
        self,
        ctx: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if PRICING_CONTEXT_STATE_KEY not in state:
            msg = (
                f"Session state must include {PRICING_CONTEXT_STATE_KEY!r} before "
                "pricing_decision runs."
            )
            raise ValueError(msg)

        pc = PricingContext.model_validate(state[PRICING_CONTEXT_STATE_KEY])
        updated = run_pricing_decision(pc)
        state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")

        yield Event(
            invocation_id=ctx.invocation_id,
            author=self.name,
            branch=ctx.branch,
        )


def build_pricing_decision_agent() -> PricingDecisionAgent:
    """Factory for ADK composition (orchestrator registers as sub-agent)."""

    return PricingDecisionAgent(
        name="pricing_decision",
        description=(
            "Runs the deterministic pricing calculator: defaults, relationship "
            "score, tier, and tier spread. Spread caps and final rate are applied "
            "by the Compliance Agent."
        ),
    )
