"""ADK ``root_agent``: LiteLLM orchestrator + deterministic sequential pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

# ADK puts only ``adk_agents/`` on sys.path — prepend backend root so ``app`` resolves.
_BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

from app.agents import (  # noqa: E402
    build_compliance_agent,
    build_customer_insight_agent,
    build_explainability_agent,
    build_policy_agent,
    build_pricing_decision_agent,
)
from app.core.settings import get_settings  # noqa: E402
from google.adk.agents import Agent, SequentialAgent  # noqa: E402
from google.adk.models.lite_llm import LiteLlm  # noqa: E402

_ORCHESTRATOR_INSTRUCTION = (
    "You are the deposit pricing orchestrator (LiteLLM).\n\n"
    "For any request to price a term deposit or to run the pricing workflow:\n"
    "- Immediately use the transfer tool to hand off to the sub-agent named "
    "`pricing_pipeline`.\n"
    "- Do not compute rates, spreads, or tiers yourself. Never skip compliance "
    "or explainability.\n\n"
    "If the user only chats (e.g. hello), respond briefly; for pricing intent, "
    "transfer to `pricing_pipeline`.\n\n"
    "The application host must set session state key `pricing_context` before "
    "the pipeline runs; if context is missing, say so and ask for customer id, "
    "product, amount, and tenor."
)


def _build_litellm() -> LiteLlm:
    """Point ADK at the repo LiteLLM OpenAI-compatible endpoint (Phase 3A)."""

    settings = get_settings()
    base = settings.litellm_base_url.strip()
    key = settings.litellm_api_key.strip()
    model = settings.llm_model.strip()
    if not (base and key and model):
        msg = (
            "LiteLLM is not configured for ADK: set LITELLM_BASE_URL, "
            "LITELLM_API_KEY, and LLM_MODEL (see repo `.env.example`)."
        )
        raise RuntimeError(msg)
    extra: dict[str, str] = {}
    if base:
        # Route through the proxy's OpenAI-compatible ``/v1/chat/completions`` surface.
        extra["custom_llm_provider"] = "openai"

    return LiteLlm(
        model=model,
        api_base=base,
        api_key=key,
        **extra,
    )


def build_pricing_pipeline() -> SequentialAgent:
    """Deterministic chain: insight → policy → decision → compliance → explain."""

    return SequentialAgent(
        name="pricing_pipeline",
        description=(
            "Runs customer insight, policy load, pricing decision, compliance "
            "(always), and explainability in strict order. No LLM at this layer."
        ),
        sub_agents=[
            build_customer_insight_agent(),
            build_policy_agent(),
            build_pricing_decision_agent(),
            build_compliance_agent(),
            build_explainability_agent(),
        ],
    )


def build_root_agent() -> Agent:
    """LlmAgent root using LiteLLM; delegates execution to ``pricing_pipeline``."""

    return Agent(
        name="pricing_orchestrator",
        description=(
            "Coordinates retail term-deposit pricing; uses LiteLLM for routing "
            "and delegates the numeric pipeline to `pricing_pipeline`."
        ),
        model=_build_litellm(),
        instruction=_ORCHESTRATOR_INSTRUCTION,
        sub_agents=[build_pricing_pipeline()],
    )


_root_agent_singleton: Agent | None = None


def __getattr__(name: str) -> Agent:
    """Lazy ``root_agent`` (module imports without LiteLLM for partial tests)."""

    global _root_agent_singleton
    if name == "root_agent":
        if _root_agent_singleton is None:
            _root_agent_singleton = build_root_agent()
        return _root_agent_singleton
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


__all__ = [
    "build_pricing_pipeline",
    "build_root_agent",
]
