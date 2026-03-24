"""MCP-backed DB queries and policy file resolution (Phase 3)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import asyncpg
import pytest
from app.db.queries import (
    get_customer_signals_bundle,
    log_pricing_audit,
    parse_audit_tool_args,
)
from app.mcp.policy_files import load_pricing_policy_file


@pytest.fixture
def policy_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "config"


def test_load_pricing_policy_td_1y(policy_dir: Path) -> None:
    out = load_pricing_policy_file("TD_1Y", 12, policy_dir)
    assert out.get("found") is True
    assert out["policy"]["product"] == "TD_1Y"
    assert out["policy"]["tenor_months"] == 12
    assert out["source_file"] == "pricing_policy_TD_1Y.json"


def test_load_pricing_policy_not_found(policy_dir: Path) -> None:
    out = load_pricing_policy_file("UNKNOWN", 99, policy_dir)
    assert out.get("code") == "POLICY_NOT_FOUND"


def test_parse_audit_tool_args() -> None:
    raw = {
        "customer_id": "C002",
        "product": "TD_1Y",
        "deposit_amount": "10000.00",
        "base_rate": "4.25",
        "relationship_score": 20,
        "spread_tier": "SILVER",
        "personalized_spread": "0.03",
        "final_rate": "4.28",
        "caps_applied": {"segment_cap_applied": False},
        "reason_codes": ["ACTIVE_REMITTANCE"],
    }
    parsed = parse_audit_tool_args(raw)
    assert parsed["deposit_amount"] == Decimal("10000.00")
    assert parsed["reason_codes"] == ["ACTIVE_REMITTANCE"]


async def _pool_or_skip() -> asyncpg.Pool:
    url = "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot"
    try:
        return await asyncpg.create_pool(url, min_size=1, max_size=2, timeout=5)
    except Exception as exc:  # noqa: BLE001 — surface skip reason
        pytest.skip(f"Postgres not reachable for integration tests: {exc}")


@pytest.mark.asyncio
async def test_get_customer_signals_bundle_c001() -> None:
    pool = await _pool_or_skip()
    try:
        out = await get_customer_signals_bundle(pool, "C001")
        assert out.get("found") is True
        assert out["customer"]["customer_id"] == "C001"
        assert out["signals"]["customer_id"] == "C001"
        assert out["customer"]["tenure_months"] == 1
    finally:
        await pool.close()


@pytest.mark.asyncio
async def test_get_customer_signals_bundle_missing() -> None:
    pool = await _pool_or_skip()
    try:
        out = await get_customer_signals_bundle(pool, "NOBODY")
        assert out.get("code") == "CUSTOMER_NOT_FOUND"
    finally:
        await pool.close()


@pytest.mark.asyncio
async def test_log_pricing_audit_round_trip() -> None:
    pool = await _pool_or_skip()
    try:
        async with pool.acquire() as conn:
            before = await conn.fetchval("SELECT COUNT(*) FROM pricing_audit")
        out = await log_pricing_audit(
            pool,
            customer_id="C002",
            product="TD_1Y",
            deposit_amount=Decimal("5000"),
            base_rate=Decimal("4.2500"),
            relationship_score=20,
            spread_tier="SILVER",
            personalized_spread=Decimal("0.0300"),
            final_rate=Decimal("4.2800"),
            caps_applied={"segment_cap_applied": False},
            reason_codes=["TEST_MCP"],
        )
        assert out.get("logged") is True
        assert out["audit_id"] > 0
        async with pool.acquire() as conn:
            after = await conn.fetchval("SELECT COUNT(*) FROM pricing_audit")
        assert after == before + 1
    finally:
        await pool.close()
