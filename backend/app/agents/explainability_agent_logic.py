"""Explainability: compact summary → LiteLLM → explanation + NBA."""

from __future__ import annotations

import json
import logging
import re
import time
from typing import Any

from litellm import acompletion

from app.agents.explainability_summary import (
    llm_not_configured_message,
    pricing_context_summary_for_llm,
)
from app.core.settings import Settings, get_settings
from app.models.pricing_context import PricingContext

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a retail banking copilot assistant.
Given ONLY the structured pricing summary (no PII beyond customer_id), produce:
1) A concise explanation (2–4 sentences) a relationship manager can use with the client.
2) One next-best action: a single concrete sentence.

Respond with ONLY a JSON object, no markdown fences:
{"explanation": "<text>", "next_best_action": "<text>"}
"""


def _llm_ready(settings: Settings) -> bool:
    return bool(
        settings.litellm_base_url.strip()
        and settings.litellm_api_key.strip()
        and settings.llm_model.strip()
    )


def _parse_json_explanation(raw: str) -> tuple[str, str]:
    """Parse model output; tolerate markdown fences."""

    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text).strip()
    try:
        data = json.loads(text)
        ex = str(data.get("explanation", "")).strip()
        nba = str(data.get("next_best_action", "")).strip()
        if ex and nba:
            return ex, nba
    except (json.JSONDecodeError, TypeError, ValueError):
        pass
    snippet = text[:2000] if text else "Unable to parse model response."
    return snippet, "Review the pricing outcome and reason codes with your supervisor."


async def _call_litellm_explanation(
    settings: Settings,
    summary: str,
) -> str:
    """Single chat completion via LiteLLM (OpenAI-compatible proxy)."""

    completion_kwargs: dict[str, Any] = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Pricing summary (structured):\n"
                    f"{summary}\n\n"
                    "Return the JSON object only."
                ),
            },
        ],
        "api_base": settings.litellm_base_url,
        "api_key": settings.litellm_api_key,
        "temperature": 0.4,
    }
    # LiteLLM proxy speaks OpenAI-compatible chat; without this, ``gemini/…`` can
    # hit native ``generateContent`` on the proxy host (405).
    if settings.litellm_base_url.strip():
        completion_kwargs["custom_llm_provider"] = "openai"

    resp = await acompletion(**completion_kwargs)
    # LiteLLM typing may return ``CustomStreamWrapper | ...``; guard for non-stream
    # chat completion shape before dereferencing ``choices``.
    choices = getattr(resp, "choices", None)
    if not isinstance(choices, list) or not choices:
        return (
            '{"explanation": "No choices from model response.", '
            '"next_best_action": "Retry or check LiteLLM logs."}'
        )
    message = getattr(choices[0], "message", None)
    content = getattr(message, "content", None) if message is not None else None
    if not content:
        return (
            '{"explanation": "No content from model.", '
            '"next_best_action": "Retry or check LiteLLM logs."}'
        )
    return str(content)


async def run_explainability(
    pc: PricingContext,
    *,
    settings: Settings | None = None,
) -> PricingContext:
    """Fill ``explanation`` and ``next_best_action``; append trace."""

    cfg = settings or get_settings()
    base_trace: dict[str, Any] = {"agent": "explainability", "llm": True}

    if not _llm_ready(cfg):
        ex, nba = llm_not_configured_message()
        return pc.model_copy(
            update={
                "explanation": ex,
                "next_best_action": nba,
                "explainability_error_code": "LLM_NOT_CONFIGURED",
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "skipped",
                        "duration_ms": 0,
                        "reason_codes": ["LLM_NOT_CONFIGURED"],
                    },
                ],
            }
        )

    summary = pricing_context_summary_for_llm(pc)
    t0 = time.perf_counter()
    try:
        raw = await _call_litellm_explanation(cfg, summary)
        explanation, nba = _parse_json_explanation(raw)
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return pc.model_copy(
            update={
                "explanation": explanation,
                "next_best_action": nba,
                "explainability_error_code": None,
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "success",
                        "duration_ms": duration_ms,
                        "reason_codes": [],
                    },
                ],
            }
        )
    except Exception as exc:
        # Routine LiteLLM failures: log message only (no traceback spam).
        logger.warning("Explainability LLM call failed: %s", exc)
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return pc.model_copy(
            update={
                "explanation": (
                    "Explanation could not be generated due to an upstream error. "
                    "See server logs."
                ),
                "next_best_action": "Retry the request or verify LiteLLM is running.",
                "explainability_error_code": "LLM_CALL_FAILED",
                "trace": [
                    *pc.trace,
                    {
                        **base_trace,
                        "status": "error",
                        "duration_ms": duration_ms,
                        "reason_codes": ["LLM_CALL_FAILED"],
                    },
                ],
            }
        )


def explainability_tool_payload(pc: PricingContext) -> dict[str, Any]:
    """JSON-friendly tool return."""

    out: dict[str, Any] = {
        "explanation": pc.explanation,
        "next_best_action": pc.next_best_action,
    }
    if pc.explainability_error_code:
        out["code"] = pc.explainability_error_code
    return out
