"""Pricing audit verification (Task 6.2).

Unit tests:
  - log_audit_from_context constructs correct args and calls log_pricing_audit
  - log_audit_from_context returns None when final_rate / base_rate missing
  - caps_applied JSONB shape (caps_trace_labels_to_flags round-trip)

Integration tests (Postgres-dependent — skipped when DB unreachable):
  - log_pricing_audit inserts row with correct field values
  - JSONB fields round-trip through INSERT + SELECT
  - Full pipeline → audit row for persona C004 (opt-in via RUN_PRICING_E2E)
"""

from __future__ import annotations

import json
import os
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, patch

import asyncpg
import pytest
from app.agents.compliance_agent_logic import caps_trace_labels_to_flags
from app.db.queries import log_pricing_audit
from app.models.customer import Customer
from app.models.pricing_context import PricingContext
from app.services.pricing_adk_runner import log_audit_from_context


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _successful_pc(**overrides: Any) -> PricingContext:
    """PricingContext that represents a completed pricing with final_rate."""
    defaults: dict[str, Any] = {
        "request_id": "audit-test-r1",
        "customer_id": "C004",
        "product": "TD_1Y",
        "deposit_amount": Decimal("100000"),
        "tenor_months": 12,
        "customer": Customer(
            customer_id="C004", customer_segment="PREMIUM", tenure_months=48
        ),
        "base_rate": Decimal("4.2500"),
        "relationship_score": 75,
        "spread_tier": "PLATINUM",
        "personalized_spread": Decimal("0.1000"),
        "final_rate": Decimal("4.3500"),
        "reason_codes": ["HIGH_BALANCE", "HAS_INVESTMENT_PRODUCT", "MULTI_PRODUCT"],
        "caps_applied": ["PRODUCT_CAP"],
        "explanation": "Test explanation.",
        "next_best_action": "Confirm with client.",
        "trace": [{"agent": "compliance", "status": "success"}],
    }
    defaults.update(overrides)
    return PricingContext(**defaults)


async def _pool_or_skip() -> asyncpg.Pool:
    url = "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot"
    try:
        return await asyncpg.create_pool(url, min_size=1, max_size=2, timeout=5)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Postgres not reachable for integration tests: {exc}")


# ===========================================================================
# A) Unit tests — log_audit_from_context
# ===========================================================================

class TestLogAuditFromContext:

    @pytest.mark.asyncio
    async def test_calls_log_pricing_audit_with_correct_args(self) -> None:
        """Verify the arg mapping from PricingContext to the query function."""
        pc = _successful_pc()
        mock_pool = AsyncMock()
        mock_log = AsyncMock(return_value={"logged": True, "audit_id": 42})

        with (
            patch(
                "app.services.pricing_adk_runner.get_db_pool",
                return_value=mock_pool,
            ),
            patch(
                "app.services.pricing_adk_runner.log_pricing_audit",
                mock_log,
            ),
        ):
            result = await log_audit_from_context(pc)

        mock_log.assert_called_once()
        call_kwargs = mock_log.call_args.kwargs
        assert call_kwargs["customer_id"] == "C004"
        assert call_kwargs["product"] == "TD_1Y"
        assert call_kwargs["deposit_amount"] == Decimal("100000")
        assert call_kwargs["base_rate"] == Decimal("4.2500")
        assert call_kwargs["relationship_score"] == 75
        assert call_kwargs["spread_tier"] == "PLATINUM"
        assert call_kwargs["personalized_spread"] == Decimal("0.1000")
        assert call_kwargs["final_rate"] == Decimal("4.3500")
        assert call_kwargs["reason_codes"] == [
            "HIGH_BALANCE",
            "HAS_INVESTMENT_PRODUCT",
            "MULTI_PRODUCT",
        ]
        # caps_applied should be the dict form, not the list form
        caps = call_kwargs["caps_applied"]
        assert isinstance(caps, dict)
        assert caps["product_cap_applied"] is True
        assert caps["max_spread_applied"] is False
        assert caps["segment_cap_applied"] is False
        assert result == {"logged": True, "audit_id": 42}

    @pytest.mark.asyncio
    async def test_returns_none_when_final_rate_missing(self) -> None:
        pc = _successful_pc(final_rate=None)
        result = await log_audit_from_context(pc)
        assert result is None

    @pytest.mark.asyncio
    async def test_returns_none_when_base_rate_missing(self) -> None:
        pc = _successful_pc(base_rate=None)
        result = await log_audit_from_context(pc)
        assert result is None

    @pytest.mark.asyncio
    async def test_defaults_score_zero_when_none(self) -> None:
        pc = _successful_pc(relationship_score=None)
        mock_pool = AsyncMock()
        mock_log = AsyncMock(return_value={"logged": True, "audit_id": 1})

        with (
            patch(
                "app.services.pricing_adk_runner.get_db_pool",
                return_value=mock_pool,
            ),
            patch(
                "app.services.pricing_adk_runner.log_pricing_audit",
                mock_log,
            ),
        ):
            await log_audit_from_context(pc)

        assert mock_log.call_args.kwargs["relationship_score"] == 0

    @pytest.mark.asyncio
    async def test_defaults_spread_tier_unknown_when_none(self) -> None:
        pc = _successful_pc(spread_tier=None)
        mock_pool = AsyncMock()
        mock_log = AsyncMock(return_value={"logged": True, "audit_id": 1})

        with (
            patch(
                "app.services.pricing_adk_runner.get_db_pool",
                return_value=mock_pool,
            ),
            patch(
                "app.services.pricing_adk_runner.log_pricing_audit",
                mock_log,
            ),
        ):
            await log_audit_from_context(pc)

        assert mock_log.call_args.kwargs["spread_tier"] == "UNKNOWN"

    @pytest.mark.asyncio
    async def test_defaults_spread_zero_when_none(self) -> None:
        pc = _successful_pc(personalized_spread=None)
        mock_pool = AsyncMock()
        mock_log = AsyncMock(return_value={"logged": True, "audit_id": 1})

        with (
            patch(
                "app.services.pricing_adk_runner.get_db_pool",
                return_value=mock_pool,
            ),
            patch(
                "app.services.pricing_adk_runner.log_pricing_audit",
                mock_log,
            ),
        ):
            await log_audit_from_context(pc)

        assert mock_log.call_args.kwargs["personalized_spread"] == Decimal("0")

    @pytest.mark.asyncio
    async def test_empty_caps_applied_produces_all_false(self) -> None:
        pc = _successful_pc(caps_applied=[])
        mock_pool = AsyncMock()
        mock_log = AsyncMock(return_value={"logged": True, "audit_id": 1})

        with (
            patch(
                "app.services.pricing_adk_runner.get_db_pool",
                return_value=mock_pool,
            ),
            patch(
                "app.services.pricing_adk_runner.log_pricing_audit",
                mock_log,
            ),
        ):
            await log_audit_from_context(pc)

        caps = mock_log.call_args.kwargs["caps_applied"]
        assert all(v is False for v in caps.values())


# ===========================================================================
# B) caps_trace_labels_to_flags coverage
# ===========================================================================

class TestCapsLabelsRoundTrip:

    def test_all_three_caps(self) -> None:
        flags = caps_trace_labels_to_flags(
            ["MAX_SPREAD_CAP", "SEGMENT_CAP", "PRODUCT_CAP"]
        )
        assert flags == {
            "max_spread_applied": True,
            "segment_cap_applied": True,
            "product_cap_applied": True,
        }

    def test_no_caps(self) -> None:
        flags = caps_trace_labels_to_flags([])
        assert all(v is False for v in flags.values())

    def test_unknown_label_ignored(self) -> None:
        flags = caps_trace_labels_to_flags(["NONSENSE_CAP", "PRODUCT_CAP"])
        assert flags["product_cap_applied"] is True
        assert flags["max_spread_applied"] is False


# ===========================================================================
# C) Integration — log_pricing_audit row fidelity (Postgres-dependent)
# ===========================================================================

@pytest.mark.asyncio
async def test_audit_row_field_fidelity() -> None:
    """INSERT + SELECT back; verify all fields including JSONB round-trip."""
    pool = await _pool_or_skip()
    try:
        caps = {"max_spread_applied": False, "segment_cap_applied": True, "product_cap_applied": True}
        reasons = ["HIGH_BALANCE", "MULTI_PRODUCT", "STALE_DATA"]

        result = await log_pricing_audit(
            pool,
            customer_id="C004",
            product="TD_1Y",
            deposit_amount=Decimal("75000.00"),
            base_rate=Decimal("4.2500"),
            relationship_score=65,
            spread_tier="PLATINUM",
            personalized_spread=Decimal("0.0500"),
            final_rate=Decimal("4.3000"),
            caps_applied=caps,
            reason_codes=reasons,
        )
        assert result["logged"] is True
        audit_id = result["audit_id"]

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM pricing_audit WHERE id = $1", audit_id
            )

        assert row is not None
        assert row["customer_id"] == "C004"
        assert row["product"] == "TD_1Y"
        assert float(row["deposit_amount"]) == 75000.00
        assert float(row["base_rate"]) == pytest.approx(4.2500, abs=1e-4)
        assert row["relationship_score"] == 65
        assert row["spread_tier"] == "PLATINUM"
        assert float(row["personalized_spread"]) == pytest.approx(0.0500, abs=1e-4)
        assert float(row["final_rate"]) == pytest.approx(4.3000, abs=1e-4)
        assert row["requested_at"] is not None

        stored_caps = json.loads(row["caps_applied"])
        assert stored_caps["segment_cap_applied"] is True
        assert stored_caps["product_cap_applied"] is True
        assert stored_caps["max_spread_applied"] is False

        stored_reasons = json.loads(row["reason_codes"])
        assert stored_reasons == ["HIGH_BALANCE", "MULTI_PRODUCT", "STALE_DATA"]
    finally:
        await pool.close()


@pytest.mark.asyncio
async def test_audit_empty_reason_codes_and_caps() -> None:
    """Edge case: no caps, no reason codes → empty JSON arrays/objects."""
    pool = await _pool_or_skip()
    try:
        result = await log_pricing_audit(
            pool,
            customer_id="C001",
            product="TD_1Y",
            deposit_amount=Decimal("5000"),
            base_rate=Decimal("4.2500"),
            relationship_score=0,
            spread_tier="STANDARD",
            personalized_spread=Decimal("0.0000"),
            final_rate=Decimal("4.2500"),
            caps_applied={},
            reason_codes=[],
        )
        audit_id = result["audit_id"]
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT caps_applied, reason_codes FROM pricing_audit WHERE id = $1",
                audit_id,
            )
        assert json.loads(row["caps_applied"]) == {}
        assert json.loads(row["reason_codes"]) == []
    finally:
        await pool.close()


@pytest.mark.asyncio
async def test_audit_with_insufficient_history_reason_code() -> None:
    """Real INSUFFICIENT_HISTORY reason code stored and retrieved."""
    pool = await _pool_or_skip()
    try:
        result = await log_pricing_audit(
            pool,
            customer_id="C001",
            product="TD_1Y",
            deposit_amount=Decimal("10000"),
            base_rate=Decimal("4.2500"),
            relationship_score=0,
            spread_tier="STANDARD",
            personalized_spread=Decimal("0.0000"),
            final_rate=Decimal("4.2500"),
            caps_applied={},
            reason_codes=["INSUFFICIENT_HISTORY"],
        )
        audit_id = result["audit_id"]
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT reason_codes FROM pricing_audit WHERE id = $1", audit_id
            )
        assert "INSUFFICIENT_HISTORY" in json.loads(row["reason_codes"])
    finally:
        await pool.close()


# ===========================================================================
# D) Full pipeline → audit row (opt-in E2E: Postgres + LiteLLM)
# ===========================================================================

@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("RUN_PRICING_E2E") != "1",
    reason="Set RUN_PRICING_E2E=1 with Postgres (seeded) + LiteLLM running",
)
async def test_e2e_pipeline_populates_audit_row() -> None:
    """Run full pipeline for C004; verify pricing_audit row inserted."""
    from app.models.pricing import PricingRecommendRequest
    from app.services.pricing_adk_runner import log_audit_from_context, run_pricing_adk

    pool = await _pool_or_skip()
    try:
        async with pool.acquire() as conn:
            before = await conn.fetchval("SELECT COUNT(*) FROM pricing_audit")

        req = PricingRecommendRequest(
            customer_id="C004",
            product="TD_1Y",
            tenor_months=12,
            deposit_amount=Decimal("100000"),
        )
        pc = await run_pricing_adk(req)

        assert pc.final_rate is not None, "Pipeline must produce final_rate"
        await log_audit_from_context(pc)

        async with pool.acquire() as conn:
            after = await conn.fetchval("SELECT COUNT(*) FROM pricing_audit")
            latest = await conn.fetchrow(
                "SELECT * FROM pricing_audit ORDER BY id DESC LIMIT 1"
            )

        assert after == before + 1
        assert latest["customer_id"] == "C004"
        assert latest["spread_tier"] == "PLATINUM"
        assert float(latest["final_rate"]) > 4.0
        stored_reasons = json.loads(latest["reason_codes"])
        assert isinstance(stored_reasons, list)
        assert len(stored_reasons) > 0
    finally:
        await pool.close()
