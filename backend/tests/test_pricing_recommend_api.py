"""FastAPI POST /api/v1/pricing/recommend (mocked pipeline runner)."""

from __future__ import annotations

import os
from decimal import Decimal
from typing import Any

import pytest
from app.main import app
from app.models.pricing_context import PricingContext
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_recommend_customer_not_found(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_run(*_a: Any, **_kw: Any) -> PricingContext:
        return PricingContext(
            request_id="r1",
            customer_id="C999",
            product="TD_1Y",
            deposit_amount=Decimal("100000"),
            tenor_months=12,
            insight_error_code="CUSTOMER_NOT_FOUND",
            trace=[{"agent": "customer_insight", "status": "error"}],
        )

    monkeypatch.setattr("app.api.v1.pricing.run_pricing_adk", fake_run)

    res = client.post(
        "/api/v1/pricing/recommend",
        json={
            "customer_id": "C999",
            "product": "TD_1Y",
            "tenor_months": 12,
            "deposit_amount": "100000",
        },
    )
    assert res.status_code == 400
    body = res.json()
    assert body["code"] == "CUSTOMER_NOT_FOUND"


def test_recommend_policy_not_found(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_run(*_a: Any, **_kw: Any) -> PricingContext:
        return PricingContext(
            request_id="r1",
            customer_id="C004",
            product="TD_1Y",
            deposit_amount=Decimal("100000"),
            tenor_months=12,
            policy_error_code="POLICY_NOT_FOUND",
            trace=[],
        )

    monkeypatch.setattr("app.api.v1.pricing.run_pricing_adk", fake_run)

    res = client.post(
        "/api/v1/pricing/recommend",
        json={
            "customer_id": "C004",
            "product": "TD_1Y",
            "tenor_months": 12,
            "deposit_amount": "100000",
        },
    )
    assert res.status_code == 400
    assert res.json()["code"] == "POLICY_NOT_FOUND"


def test_recommend_pipeline_failed_no_final_rate(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_run(*_a: Any, **_kw: Any) -> PricingContext:
        return PricingContext(
            request_id="r1",
            customer_id="C004",
            product="TD_1Y",
            deposit_amount=Decimal("100000"),
            tenor_months=12,
            trace=[{"agent": "pricing_decision", "status": "error"}],
        )

    monkeypatch.setattr("app.api.v1.pricing.run_pricing_adk", fake_run)

    res = client.post(
        "/api/v1/pricing/recommend",
        json={
            "customer_id": "C004",
            "product": "TD_1Y",
            "tenor_months": 12,
            "deposit_amount": "100000",
        },
    )
    assert res.status_code == 500
    assert res.json()["code"] == "PRICING_PIPELINE_FAILED"


def test_recommend_success_shape(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_run(*_a: Any, **_kw: Any) -> PricingContext:
        return PricingContext(
            request_id="r1",
            customer_id="C004",
            product="TD_1Y",
            deposit_amount=Decimal("100000"),
            tenor_months=12,
            base_rate=Decimal("4.2500"),
            relationship_score=65,
            spread_tier="PLATINUM",
            personalized_spread=Decimal("0.1000"),
            final_rate=Decimal("4.3500"),
            reason_codes=["HIGH_BALANCE"],
            caps_applied=["PRODUCT_CAP"],
            explanation="Synthetic explanation for test.",
            next_best_action="Confirm funding timeline with the client.",
            trace=[{"agent": "customer_insight", "status": "success"}],
        )

    async def fake_audit(*_a: Any, **_kw: Any) -> dict[str, Any]:
        return {"logged": True, "audit_id": 42}

    monkeypatch.setattr("app.api.v1.pricing.run_pricing_adk", fake_run)
    monkeypatch.setattr("app.api.v1.pricing.log_audit_from_context", fake_audit)

    res = client.post(
        "/api/v1/pricing/recommend",
        json={
            "customer_id": "C004",
            "product": "TD_1Y",
            "tenor_months": 12,
            "deposit_amount": "100000",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["spread_tier"] == "PLATINUM"
    assert data["request_id"] == "r1"
    assert data["next_best_action"] == "Confirm funding timeline with the client."
    assert len(data["trace"]) >= 1


@pytest.mark.skipif(
    os.getenv("RUN_PRICING_E2E") != "1",
    reason="Set RUN_PRICING_E2E=1 with Postgres (C001–C005) + LiteLLM running",
)
def test_e2e_c004_platinum_trace(client: TestClient) -> None:
    """In-process E2E: real ADK + DB + LiteLLM (opt-in)."""

    res = client.post(
        "/api/v1/pricing/recommend",
        json={
            "customer_id": "C004",
            "product": "TD_1Y",
            "tenor_months": 12,
            "deposit_amount": "100000",
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["spread_tier"] == "PLATINUM"
    assert isinstance(data.get("trace"), list)
    assert len(data["trace"]) >= 1
