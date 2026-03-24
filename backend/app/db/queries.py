"""Parameterized asyncpg queries for customers, signals, and pricing_audit."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import Any

import asyncpg

from app.models.customer import Customer, CustomerSignals

# When signals row is missing: non-null date; calculator treats 1970 as stale.
_SIGNAL_FALLBACK_FRESHNESS = date(1970, 1, 1)


def _row_to_bundle(
    row: asyncpg.Record | None,
) -> tuple[Customer, CustomerSignals] | None:
    """Map joined customers + customer_signals row to domain models."""

    if row is None:
        return None
    cid = row["customer_id"]
    customer = Customer(
        customer_id=cid,
        customer_segment=row["customer_segment"] or "STANDARD",
        tenure_months=int(row["tenure_months"] or 0),
        created_at=row["created_at"],
    )
    bal = row["avg_monthly_balance"]
    if bal is not None:
        bal_dec: Decimal | None = Decimal(str(bal))
    else:
        bal_dec = None
    sig_date = row["signal_freshness_date"]
    if sig_date is None:
        sig_date = _SIGNAL_FALLBACK_FRESHNESS
    signals = CustomerSignals(
        customer_id=cid,
        avg_monthly_balance=bal_dec,
        local_transfer_count=int(row["local_transfer_count"] or 0),
        intl_remittance_count=int(row["intl_remittance_count"] or 0),
        salary_credit_count=int(row["salary_credit_count"] or 0),
        product_holding_count=int(row["product_holding_count"] or 0),
        has_investment_product=bool(row["has_investment_product"]),
        signal_freshness_date=sig_date,
        updated_at=row["signals_updated_at"],
    )
    return customer, signals


async def get_customer_signals_bundle(
    pool: asyncpg.Pool,
    customer_id: str,
) -> dict[str, Any]:
    """Load customer + signals for MCP/agents; returns JSON-shaped dict or error."""

    sql = """
        SELECT
            c.customer_id,
            c.customer_segment,
            c.tenure_months,
            c.created_at,
            s.avg_monthly_balance,
            s.local_transfer_count,
            s.intl_remittance_count,
            s.salary_credit_count,
            s.product_holding_count,
            s.has_investment_product,
            s.signal_freshness_date,
            s.updated_at AS signals_updated_at
        FROM customers c
        LEFT JOIN customer_signals s ON s.customer_id = c.customer_id
        WHERE c.customer_id = $1
        """
    async with pool.acquire() as conn:
        row = await conn.fetchrow(sql, customer_id.strip())
    bundle = _row_to_bundle(row)
    if bundle is None:
        return {
            "error": "Customer not found.",
            "code": "CUSTOMER_NOT_FOUND",
        }
    customer, signals = bundle
    return {
        "found": True,
        "customer": customer.model_dump(mode="json"),
        "signals": signals.model_dump(mode="json"),
    }


async def log_pricing_audit(
    pool: asyncpg.Pool,
    *,
    customer_id: str,
    product: str,
    deposit_amount: Decimal,
    base_rate: Decimal,
    relationship_score: int,
    spread_tier: str,
    personalized_spread: Decimal,
    final_rate: Decimal,
    caps_applied: dict[str, Any] | None,
    reason_codes: list[str],
) -> dict[str, Any]:
    """Append one row to pricing_audit (immutable log)."""

    sql = """
        INSERT INTO pricing_audit (
            customer_id,
            product,
            deposit_amount,
            base_rate,
            relationship_score,
            spread_tier,
            personalized_spread,
            final_rate,
            caps_applied,
            reason_codes
        )
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9::jsonb, $10::jsonb)
        RETURNING id
        """
    caps_json = json.dumps(caps_applied if caps_applied is not None else {})
    reasons_json = json.dumps(reason_codes)
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            sql,
            customer_id.strip(),
            product.strip(),
            deposit_amount,
            base_rate,
            relationship_score,
            spread_tier.strip(),
            personalized_spread,
            final_rate,
            caps_json,
            reasons_json,
        )
    audit_id = int(row["id"]) if row else 0
    return {"logged": True, "audit_id": audit_id}


def parse_audit_tool_args(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize MCP JSON payloads into types for log_pricing_audit."""

    def _dec(key: str) -> Decimal:
        v = raw[key]
        return Decimal(str(v))

    return {
        "customer_id": str(raw["customer_id"]),
        "product": str(raw["product"]),
        "deposit_amount": _dec("deposit_amount"),
        "base_rate": _dec("base_rate"),
        "relationship_score": int(raw["relationship_score"]),
        "spread_tier": str(raw["spread_tier"]),
        "personalized_spread": _dec("personalized_spread"),
        "final_rate": _dec("final_rate"),
        "caps_applied": raw.get("caps_applied"),
        "reason_codes": list(raw.get("reason_codes") or []),
    }
