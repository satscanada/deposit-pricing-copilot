"""ADK tool mirroring filesystem_mcp ``get_pricing_policy``; may merge session state."""

from __future__ import annotations

import asyncio
import time
from typing import Any

from google.adk.agents import Context

from app.agents.policy_agent_logic import apply_pricing_policy_bundle
from app.core.settings import get_settings
from app.mcp.policy_files import load_pricing_policy_file
from app.models.pricing_context import PRICING_CONTEXT_STATE_KEY, PricingContext


def build_policy_function_tools() -> list:
    """ADK-wrapped tools for orchestrators that register function tools explicitly."""

    from google.adk.tools import FunctionTool

    return [FunctionTool(get_pricing_policy)]


async def get_pricing_policy(
    product: str,
    tenor_months: int,
    tool_context: Context,
) -> dict[str, Any]:
    """Return policy JSON for product + tenor (filesystem MCP parity)."""

    settings = get_settings()
    t0 = time.perf_counter()
    bundle = await asyncio.to_thread(
        load_pricing_policy_file,
        product.strip(),
        int(tenor_months),
        settings.pricing_policy_dir,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)

    if PRICING_CONTEXT_STATE_KEY in tool_context.state:
        raw_pc = tool_context.state[PRICING_CONTEXT_STATE_KEY]
        pc = PricingContext.model_validate(raw_pc)
        if (
            pc.product.strip() == product.strip()
            and int(pc.tenor_months) == int(tenor_months)
        ):
            updated = apply_pricing_policy_bundle(pc, bundle, duration_ms)
            tool_context.state[PRICING_CONTEXT_STATE_KEY] = updated.model_dump(
                mode="json"
            )

    return bundle
