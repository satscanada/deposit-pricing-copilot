"""ADK agent: load pricing policy JSON from disk (deterministic, no LLM)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import override

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events.event import Event

from app.agents.policy_agent_logic import run_policy_load
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


class PolicyAgent(BaseAgent):
    """Reads ``pricing_context`` from session; loads policy; writes back."""

    @override
    async def _run_async_impl(
        self,
        ctx: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if PRICING_CONTEXT_STATE_KEY not in state:
            msg = (
                f"Session state must include {PRICING_CONTEXT_STATE_KEY!r} before "
                "policy_agent runs."
            )
            raise ValueError(msg)

        pc = PricingContext.model_validate(state[PRICING_CONTEXT_STATE_KEY])
        updated = await run_policy_load(pc)
        state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")

        yield Event(
            invocation_id=ctx.invocation_id,
            author=self.name,
            branch=ctx.branch,
        )


def build_policy_agent() -> PolicyAgent:
    """Factory for ADK composition (orchestrator registers as sub-agent)."""

    return PolicyAgent(
        name="policy",
        description=(
            "Loads the pricing policy JSON for the request product and tenor from "
            "the configured policy directory (read-only). Does not call an LLM."
        ),
    )
