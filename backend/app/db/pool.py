"""Process-wide asyncpg pool for in-process agents/API (MCP uses its own pool)."""

from __future__ import annotations

import asyncpg

from app.core.settings import get_settings

_pool: asyncpg.Pool | None = None


async def get_db_pool() -> asyncpg.Pool:
    """Lazily create a small pool for in-process DB access (agents, API)."""

    global _pool
    if _pool is None:
        settings = get_settings()
        _pool = await asyncpg.create_pool(
            settings.database_url,
            min_size=1,
            max_size=5,
            command_timeout=60,
        )
    return _pool


async def close_db_pool() -> None:
    """Close the process-global pool (e.g. app shutdown)."""

    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
