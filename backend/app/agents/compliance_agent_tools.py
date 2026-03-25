"""ADK tool: apply spread caps and final rate into session ``pricing_context``."""

from __future__ import annotations

from typing import Any

from google.adk.agents import Context

from app.agents.compliance_agent_logic import (
    compliance_tool_payload,
    run_compliance,
)
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


def build_compliance_function_tools() -> list:
    """ADK-wrapped tools for orchestrators that register function tools explicitly."""

    from google.adk.tools import FunctionTool

    return [FunctionTool(apply_spread_caps)]


async def apply_spread_caps(tool_context: Context) -> dict[str, Any]:
    """Apply caps to tier spread; set ``final_rate`` on ``pricing_context``."""

    if PRICING_CONTEXT_STATE_KEY not in tool_context.state:
        return {"ok": False, "code": "MISSING_PRICING_CONTEXT"}

    raw_pc = tool_context.state[PRICING_CONTEXT_STATE_KEY]
    pc = PricingContext.model_validate(raw_pc)
    updated = run_compliance(pc)
    tool_context.state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(mode="json")
    return compliance_tool_payload(updated)
