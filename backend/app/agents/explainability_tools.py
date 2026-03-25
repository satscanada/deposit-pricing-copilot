"""ADK tool: run explainability into session ``pricing_context``."""

from __future__ import annotations

from typing import Any

from google.adk.agents import Context

from app.agents.explainability_agent_logic import (
    explainability_tool_payload,
    run_explainability,
)
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


def build_explainability_function_tools() -> list:
    """ADK-wrapped tools for orchestrators that register function tools explicitly."""

    from google.adk.tools import FunctionTool

    return [FunctionTool(generate_explanation)]


async def generate_explanation(tool_context: Context) -> dict[str, Any]:
    """Call LiteLLM to fill ``explanation`` and ``next_best_action``."""

    if PRICING_CONTEXT_STATE_KEY not in tool_context.state:
        return {"code": "MISSING_PRICING_CONTEXT"}

    raw_pc = tool_context.state[PRICING_CONTEXT_STATE_KEY]
    pc = PricingContext.model_validate(raw_pc)
    updated = await run_explainability(pc)
    tool_context.state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")
    return explainability_tool_payload(updated)
