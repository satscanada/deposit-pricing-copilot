#!/usr/bin/env python3
"""Seed customers and customer_signals for personas C001–C005 (Development Plan).

Run from `backend/` (loads repo `.env` explicitly):

    cd backend && uv run --env-file ../.env python ../scripts/seed_db.py

`DATABASE_URL` must target the Compose Postgres port (host **5433** in this repo).

For the Docker full-stack demo, **`./scripts/docker_up.sh`** runs this script (with **`uv run --env-file ../.env`**) before starting the `demo` Compose profile.
"""

from __future__ import annotations

import asyncio
import os
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import asyncpg
from dotenv import load_dotenv

_REPO_ROOT = Path(__file__).resolve().parents[1]

# Persona C001 — new customer (short tenure; calculator will apply INSUFFICIENT_HISTORY).
C001_TENURE_MONTHS = 1
C001_BALANCE = Decimal("0")
C001_LOCAL_TRANSFERS = 0
C001_INTL_REMITTANCES = 0
C001_SALARY_CREDITS = 0
C001_PRODUCTS = 0
C001_HAS_INVESTMENT = False

# Persona C002 — basic saver → ~SILVER score band (20–39): 50K, 2 products + activity.
C002_TENURE_MONTHS = 18
C002_BALANCE = Decimal("50000")
C002_LOCAL_TRANSFERS = 0
C002_INTL_REMITTANCES = 2
C002_SALARY_CREDITS = 3
C002_PRODUCTS = 2
C002_HAS_INVESTMENT = False

# Persona C003 — active transactor → ~GOLD (40–59).
C003_TENURE_MONTHS = 36
C003_BALANCE = Decimal("80000")
C003_LOCAL_TRANSFERS = 10
C003_INTL_REMITTANCES = 2
C003_SALARY_CREDITS = 3
C003_PRODUCTS = 3
C003_HAS_INVESTMENT = False

# Persona C004 — high value → ~PLATINUM (60–79); avoid extra counts that push to ELITE.
C004_TENURE_MONTHS = 48
C004_BALANCE = Decimal("150000")
C004_LOCAL_TRANSFERS = 0
C004_INTL_REMITTANCES = 0
C004_SALARY_CREDITS = 0
C004_PRODUCTS = 4
C004_HAS_INVESTMENT = True

# Persona C005 — elite → max weighted score (80–100).
C005_TENURE_MONTHS = 72
C005_BALANCE = Decimal("250000")
C005_LOCAL_TRANSFERS = 12
C005_INTL_REMITTANCES = 3
C005_SALARY_CREDITS = 4
C005_PRODUCTS = 5
C005_HAS_INVESTMENT = True

_SIGNAL_FRESHNESS = date(2026, 3, 1)


def _load_env() -> None:
    load_dotenv(_REPO_ROOT / ".env")
    load_dotenv(_REPO_ROOT / "backend" / ".env", override=False)


def _database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        print("DATABASE_URL is not set. Copy .env.example to .env or export DATABASE_URL.", file=sys.stderr)
        sys.exit(1)
    return url


async def _seed(conn: asyncpg.Connection) -> None:
    rows: list[tuple[str, str, int, tuple]] = [
        (
            "C001",
            "STANDARD",
            C001_TENURE_MONTHS,
            (
                C001_BALANCE,
                C001_LOCAL_TRANSFERS,
                C001_INTL_REMITTANCES,
                C001_SALARY_CREDITS,
                C001_PRODUCTS,
                C001_HAS_INVESTMENT,
            ),
        ),
        (
            "C002",
            "STANDARD",
            C002_TENURE_MONTHS,
            (
                C002_BALANCE,
                C002_LOCAL_TRANSFERS,
                C002_INTL_REMITTANCES,
                C002_SALARY_CREDITS,
                C002_PRODUCTS,
                C002_HAS_INVESTMENT,
            ),
        ),
        (
            "C003",
            "STANDARD",
            C003_TENURE_MONTHS,
            (
                C003_BALANCE,
                C003_LOCAL_TRANSFERS,
                C003_INTL_REMITTANCES,
                C003_SALARY_CREDITS,
                C003_PRODUCTS,
                C003_HAS_INVESTMENT,
            ),
        ),
        (
            "C004",
            "PREMIUM",
            C004_TENURE_MONTHS,
            (
                C004_BALANCE,
                C004_LOCAL_TRANSFERS,
                C004_INTL_REMITTANCES,
                C004_SALARY_CREDITS,
                C004_PRODUCTS,
                C004_HAS_INVESTMENT,
            ),
        ),
        (
            "C005",
            "PREMIUM",
            C005_TENURE_MONTHS,
            (
                C005_BALANCE,
                C005_LOCAL_TRANSFERS,
                C005_INTL_REMITTANCES,
                C005_SALARY_CREDITS,
                C005_PRODUCTS,
                C005_HAS_INVESTMENT,
            ),
        ),
    ]

    async with conn.transaction():
        for customer_id, segment, tenure, sig in rows:
            bal, local_t, intl_t, sal, products, has_inv = sig
            await conn.execute(
                """
                INSERT INTO customers (customer_id, customer_segment, tenure_months)
                VALUES ($1, $2, $3)
                ON CONFLICT (customer_id) DO UPDATE SET
                  customer_segment = EXCLUDED.customer_segment,
                  tenure_months = EXCLUDED.tenure_months;
                """,
                customer_id,
                segment,
                tenure,
            )
            await conn.execute(
                """
                INSERT INTO customer_signals (
                  customer_id,
                  avg_monthly_balance,
                  local_transfer_count,
                  intl_remittance_count,
                  salary_credit_count,
                  product_holding_count,
                  has_investment_product,
                  signal_freshness_date
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                ON CONFLICT (customer_id) DO UPDATE SET
                  avg_monthly_balance = EXCLUDED.avg_monthly_balance,
                  local_transfer_count = EXCLUDED.local_transfer_count,
                  intl_remittance_count = EXCLUDED.intl_remittance_count,
                  salary_credit_count = EXCLUDED.salary_credit_count,
                  product_holding_count = EXCLUDED.product_holding_count,
                  has_investment_product = EXCLUDED.has_investment_product,
                  signal_freshness_date = EXCLUDED.signal_freshness_date,
                  updated_at = NOW();
                """,
                customer_id,
                bal,
                local_t,
                intl_t,
                sal,
                products,
                has_inv,
                _SIGNAL_FRESHNESS,
            )


async def main() -> None:
    _load_env()
    url = _database_url()
    conn = await asyncpg.connect(url)
    try:
        await _seed(conn)
    finally:
        await conn.close()
    print("Seeded 5 personas (C001–C005) into customers + customer_signals.")


if __name__ == "__main__":
    asyncio.run(main())
