"""Deterministic policy load: filesystem policy JSON → PricingContext (no LLM)."""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any

from app.core.settings import get_settings
from app.mcp.policy_files import load_pricing_policy_file
from app.models.policy import PricingPolicy
from app.models.pricing_context import PricingContext


def apply_pricing_policy_bundle(
    pc: PricingContext,
    bundle: dict[str, Any],
    duration_ms: int,
) -> PricingContext:
    """Merge load_pricing_policy_file result into context and append trace."""

    base_trace: dict[str, Any] = {
        "agent": "policy",
        "mcp_calls": ["get_pricing_policy"],
        "duration_ms": duration_ms,
    }
    if not bundle.get("found"):
        code = str(bundle.get("code") or "POLICY_NOT_FOUND")
        return pc.model_copy(
            update={
                "policy": None,
                "base_rate": None,
                "policy_error_code": code,
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "error",
                        "reason_codes": [code],
                    },
                ],
            }
        )

    policy = PricingPolicy.model_validate(bundle["policy"])
    return pc.model_copy(
        update={
            "policy": policy,
            "base_rate": policy.base_rate,
            "policy_error_code": None,
            "trace": [
                *pc.trace,
                {
                    **base_trace,
                    "status": "success",
                    "reason_codes": [],
                },
            ],
        }
    )


async def run_policy_load(
    pc: PricingContext,
    *,
    policy_dir: Path | None = None,
) -> PricingContext:
    """Load policy for ``pc.product`` and ``pc.tenor_months``."""

    settings = get_settings()
    directory = policy_dir if policy_dir is not None else settings.pricing_policy_dir
    t0 = time.perf_counter()
    bundle = await asyncio.to_thread(
        load_pricing_policy_file,
        pc.product,
        pc.tenor_months,
        directory,
    )
    duration_ms = int((time.perf_counter() - t0) * 1000)
    return apply_pricing_policy_bundle(pc, bundle, duration_ms)
