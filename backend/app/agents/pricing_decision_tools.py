"""ADK tool: run pre-compliance pricing into session ``pricing_context``."""

from __future__ import annotations

from typing import Any

from google.adk.agents import Context

from app.agents.pricing_decision_logic import (
    pricing_decision_tool_payload,
    run_pricing_decision,
)
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


def build_pricing_decision_function_tools() -> list:
    """ADK-wrapped tools for orchestrators that register function tools explicitly."""

    from google.adk.tools import FunctionTool

    return [FunctionTool(calculate_pricing)]


async def calculate_pricing(tool_context: Context) -> dict[str, Any]:
    """Apply defaults, score, and tier spread using ``pricing_context`` (no caps here).

    Reads and writes ``pricing_context`` in session state. Caps and ``final_rate``
    are applied by the Compliance Agent.
    """

    if PRICING_CONTEXT_STATE_KEY not in tool_context.state:
        return {"ok": False, "code": "MISSING_PRICING_CONTEXT"}

    raw_pc = tool_context.state[PRICING_CONTEXT_STATE_KEY]
    pc = PricingContext.model_validate(raw_pc)
    updated = run_pricing_decision(pc)
    tool_context.state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")
    return pricing_decision_tool_payload(updated)
