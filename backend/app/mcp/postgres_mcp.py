"""MCP server: PostgreSQL tools for customer signals and pricing_audit logging."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any

import asyncpg
from mcp.server.fastmcp import Context, FastMCP

from app.core.settings import get_settings
from app.db.queries import (
    get_customer_signals_bundle,
    log_pricing_audit,
    parse_audit_tool_args,
)


@dataclass
class _PostgresLifespan:
    pool: asyncpg.Pool


@asynccontextmanager
async def _lifespan(_server: FastMCP) -> AsyncIterator[_PostgresLifespan]:
    settings = get_settings()
    pool = await asyncpg.create_pool(
        settings.database_url,
        min_size=1,
        max_size=5,
        command_timeout=60,
    )
    try:
        yield _PostgresLifespan(pool=pool)
    finally:
        await pool.close()


mcp = FastMCP(
    "deposit-pricing-postgres",
    instructions=("Postgres tools: customer_signals read; pricing_audit append."),
    lifespan=_lifespan,
)


@mcp.tool()
async def get_customer_signals(customer_id: str, ctx: Context) -> dict[str, Any]:
    """Fetch customer + customer_signals, or CUSTOMER_NOT_FOUND."""

    state: _PostgresLifespan = ctx.request_context.lifespan_context
    return await get_customer_signals_bundle(state.pool, customer_id)


@mcp.tool()
async def log_pricing_decision(record: dict[str, Any], ctx: Context) -> dict[str, Any]:
    """Append a pricing decision to pricing_audit (immutable log).

    `record` keys: customer_id, product, deposit_amount, base_rate, relationship_score,
    spread_tier, personalized_spread, final_rate, caps_applied (object, optional),
    reason_codes (list of strings).
    """

    state: _PostgresLifespan = ctx.request_context.lifespan_context
    try:
        args = parse_audit_tool_args(record)
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "error": f"Invalid audit record: {exc}",
            "code": "INVALID_AUDIT_PAYLOAD",
        }
    return await log_pricing_audit(state.pool, **args)


def main() -> None:
    """Run stdio MCP (from backend: uv run python -m app.mcp.postgres_mcp)."""

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
