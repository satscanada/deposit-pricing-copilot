"""ADK agent: explanation + next-best action via LiteLLM (optional tools)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import override

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events.event import Event

from app.agents.explainability_agent_logic import run_explainability
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


class ExplainabilityAgent(BaseAgent):
    """Reads ``pricing_context``; calls LiteLLM; writes narrative fields."""

    @override
    async def _run_async_impl(
        self,
        ctx: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if PRICING_CONTEXT_STATE_KEY not in state:
            msg = (
                f"Session state must include {PRICING_CONTEXT_STATE_KEY!r} before "
                "explainability runs."
            )
            raise ValueError(msg)

        pc = PricingContext.model_validate(state[PRICING_CONTEXT_STATE_KEY])
        updated = await run_explainability(pc)
        state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")

        yield Event(
            invocation_id=ctx.invocation_id,
            author=self.name,
            branch=ctx.branch,
        )


def build_explainability_agent() -> ExplainabilityAgent:
    """Factory for ADK composition (orchestrator registers as sub-agent)."""

    return ExplainabilityAgent(
        name="explainability",
        description=(
            "Generates a client-facing explanation and one next-best action using "
            "LiteLLM (structured summary only — no raw DB or full policy JSON)."
        ),
    )
