"""Explainability summary and LiteLLM path (mocked)."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest
from app.agents.explainability_agent_logic import run_explainability
from app.agents.explainability_summary import pricing_context_summary_for_llm
from app.core.settings import Settings
from app.models.customer import Customer
from app.models.policy import PricingPolicy
from app.models.pricing_context import PricingContext


@pytest.fixture
def td_policy() -> PricingPolicy:
    path = Path(__file__).resolve().parents[1] / "config" / "pricing_policy_TD_1Y.json"
    return PricingPolicy.model_validate_json(path.read_text(encoding="utf-8"))


def _sample_pc(td_policy: PricingPolicy) -> PricingContext:
    return PricingContext(
        request_id="r1",
        customer_id="C004",
        product="TD_1Y",
        deposit_amount=Decimal("10000"),
        tenor_months=12,
        customer=Customer(
            customer_id="C004",
            customer_segment="PREMIUM",
            tenure_months=48,
        ),
        policy=td_policy,
        base_rate=td_policy.base_rate,
        relationship_score=75,
        spread_tier="PLATINUM",
        personalized_spread=Decimal("0.1"),
        final_rate=Decimal("4.35"),
        reason_codes=["HIGH_BALANCE", "MULTI_PRODUCT"],
    )


def test_pricing_context_summary_includes_tier_and_score(
    td_policy: PricingPolicy,
) -> None:
    text = pricing_context_summary_for_llm(_sample_pc(td_policy))
    assert "PLATINUM" in text
    assert "75" in text
    assert "final_rate" in text


@pytest.mark.asyncio
async def test_run_explainability_without_llm_env(
    td_policy: PricingPolicy,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("LITELLM_BASE_URL", "")
    monkeypatch.setenv("LITELLM_API_KEY", "")
    monkeypatch.setenv("LLM_MODEL", "")
    from app.core.settings import get_settings

    get_settings.cache_clear()
    try:
        out = await run_explainability(_sample_pc(td_policy))
        assert out.explainability_error_code == "LLM_NOT_CONFIGURED"
        assert out.explanation is not None
        assert out.next_best_action is not None
    finally:
        get_settings.cache_clear()


@pytest.mark.asyncio
async def test_run_explainability_mock_acompletion(
    td_policy: PricingPolicy,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_acompletion(**_kwargs: object) -> object:
        class Msg:
            content = (
                '{"explanation": "Competitive TD rate for this relationship.", '
                '"next_best_action": "Confirm booking with the client today."}'
            )

        class Choice:
            message = Msg()

        class Resp:
            choices = [Choice()]

        return Resp()

    monkeypatch.setattr(
        "app.agents.explainability_agent_logic.acompletion",
        fake_acompletion,
    )
    settings = Settings(
        database_url="postgresql://u:p@127.0.0.1:5433/pricing_copilot",
        litellm_base_url="http://127.0.0.1:4000/v1",
        litellm_api_key="sk-test",
        llm_model="gemini/gemini-2.0-flash",
    )
    out = await run_explainability(_sample_pc(td_policy), settings=settings)
    assert out.explainability_error_code is None
    assert "Competitive" in (out.explanation or "")
    assert out.next_best_action is not None
    assert out.trace[-1]["agent"] == "explainability"
    assert out.trace[-1]["status"] == "success"
