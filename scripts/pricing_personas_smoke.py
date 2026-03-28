#!/usr/bin/env python3
"""Phase 4.7 smoke: C001–C005 expected tiers + explanation (same path as the API).

Requires: Postgres seeded (C001–C005), LiteLLM up, repo ``.env`` with DATABASE_URL + LITELLM_*.

Run from repo root::

    cd backend && uv run --env-file ../.env python ../scripts/pricing_personas_smoke.py
"""

from __future__ import annotations

import asyncio
import os
import sys
from decimal import Decimal
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent / "backend"


def _bootstrap_path() -> None:
    sys.path.insert(0, str(BACKEND_ROOT))
    os.chdir(BACKEND_ROOT)
    os.environ.setdefault("ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS", "true")


async def _main() -> None:
    _bootstrap_path()

    from app.models.pricing import PricingRequest
    from app.services.pricing_adk_runner import run_pricing_adk

    expected: dict[str, str] = {
        "C001": "STANDARD",
        "C002": "SILVER",
        "C003": "GOLD",
        "C004": "PLATINUM",
        "C005": "ELITE",
    }
    deposit = Decimal("100000")
    for customer_id, tier in expected.items():
        req = PricingRequest(
            customer_id=customer_id,
            product="TD_1Y",
            tenor_months=12,
            deposit_amount=deposit,
        )
        pc = await run_pricing_adk(req)
        got = pc.spread_tier
        if got != tier:
            msg = f"{customer_id}: expected spread_tier={tier!r}, got {got!r}"
            raise SystemExit(msg)
        if not (pc.explanation or "").strip():
            msg = f"{customer_id}: expected non-empty explanation from explainability"
            raise SystemExit(msg)
        print(f"{customer_id} OK tier={got}")

    print("pricing_personas_smoke: all personas passed.")


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
