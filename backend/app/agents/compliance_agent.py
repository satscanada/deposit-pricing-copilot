"""ADK agent: apply spread caps and final rate (deterministic, no LLM)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import override

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events.event import Event

from app.agents.compliance_agent_logic import run_compliance
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


class ComplianceAgent(BaseAgent):
    """Load context; apply caps; write capped spread and ``final_rate``."""

    @override
    async def _run_async_impl(
        self,
        ctx: InvocationContext,
    ) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        if PRICING_CONTEXT_STATE_KEY not in state:
            msg = (
                f"Session state must include {PRICING_CONTEXT_STATE_KEY!r} before "
                "compliance runs."
            )
            raise ValueError(msg)

        pc = PricingContext.model_validate(state[PRICING_CONTEXT_STATE_KEY])
        updated = run_compliance(pc)
        state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")

        yield Event(
            invocation_id=ctx.invocation_id,
            author=self.name,
            branch=ctx.branch,
        )


def build_compliance_agent() -> ComplianceAgent:
    """Factory for ADK composition (orchestrator registers as sub-agent)."""

    return ComplianceAgent(
        name="compliance",
        description=(
            "Applies max spread, segment, and product caps to the tier spread, "
            "then sets the final rate (base + capped spread). Runs on every request."
        ),
    )
