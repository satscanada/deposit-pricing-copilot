"""ADK root agent wiring (lazy ``root_agent``; LiteLLM env for full build)."""

from __future__ import annotations

import importlib
import sys

import pytest
from google.adk.agents import Agent, SequentialAgent

_AGENT_MODULE = "adk_agents.deposit_pricing.agent"


@pytest.fixture
def _reload_agent_module(monkeypatch: pytest.MonkeyPatch) -> None:
    """Env for Settings + LiteLLM; fresh import of agent module."""

    monkeypatch.setenv(
        "ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS",
        "true",
    )
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot",
    )
    monkeypatch.setenv("LITELLM_BASE_URL", "http://127.0.0.1:4000/v1")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test-local")
    monkeypatch.setenv("LLM_MODEL", "gemini/gemini-2.0-flash")
    sys.modules.pop(_AGENT_MODULE, None)
    importlib.invalidate_caches()
    importlib.import_module(_AGENT_MODULE)


def test_root_agent_is_llm_agent_with_sequential_pipeline(
    _reload_agent_module: None,
) -> None:
    mod = sys.modules[_AGENT_MODULE]
    root = mod.root_agent
    assert isinstance(root, Agent)
    assert root.name == "pricing_orchestrator"
    assert len(root.sub_agents) == 1
    pipe = root.sub_agents[0]
    assert isinstance(pipe, SequentialAgent)
    assert pipe.name == "pricing_pipeline"
    assert [a.name for a in pipe.sub_agents] == [
        "customer_insight",
        "policy",
        "pricing_decision",
        "compliance",
        "explainability",
    ]


def test_build_root_agent_without_litellm_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://pricing_user:pricing_pass@127.0.0.1:5433/pricing_copilot",
    )
    monkeypatch.setenv("LITELLM_BASE_URL", "")
    monkeypatch.setenv("LITELLM_API_KEY", "")
    monkeypatch.setenv("LLM_MODEL", "")
    sys.modules.pop(_AGENT_MODULE, None)
    importlib.invalidate_caches()
    mod = importlib.import_module(_AGENT_MODULE)
    with pytest.raises(RuntimeError, match="LiteLLM is not configured"):
        mod.build_root_agent()
