"""Health endpoint smoke tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def api_client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot",
    )
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key-not-used")
    from app.main import app

    with TestClient(app) as client:
        yield client


def test_health_returns_ok(api_client: TestClient) -> None:
    response = api_client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
