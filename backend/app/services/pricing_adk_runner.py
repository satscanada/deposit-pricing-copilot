"""Run the deposit pricing pipeline (same steps as ADK ``pricing_pipeline``).

``BaseAgent`` code mutates ``ctx.session.state`` in place, but ADK's
``InMemorySessionService`` only persists ``event.actions.state_delta``.
So ``Runner`` + ``get_session`` can leave ``pricing_context`` unchanged.
The FastAPI path runs the same ordered logic as the sequential agents:
insight → policy → decision → compliance → explainability.

``adk web`` keeps ``root_agent`` for interactive runs; this module backs HTTP and smoke.
"""

from __future__ import annotations

import logging
import uuid
from decimal import Decimal
from typing import Any

from app.agents.compliance_agent_logic import (
    caps_trace_labels_to_flags,
    run_compliance,
)
from app.agents.customer_insight_logic import run_customer_insight
from app.agents.explainability_agent_logic import run_explainability
from app.agents.policy_agent_logic import run_policy_load
from app.agents.pricing_decision_logic import run_pricing_decision
from app.db.pool import get_db_pool
from app.db.queries import log_pricing_audit
from app.models.pricing import (
    PricingRecommendResponse,
    PricingRequest,
)
from app.models.pricing_context import PricingContext

logger = logging.getLogger(__name__)


def _new_pricing_context(req: PricingRequest, request_id: str) -> PricingContext:
    return PricingContext(
        request_id=request_id,
        customer_id=req.customer_id,
        product=req.product,
        deposit_amount=req.deposit_amount,
        tenor_months=req.tenor_months,
    )


async def run_pricing_adk(
    req: PricingRequest,
    *,
    request_id: str | None = None,
    user_id: str | None = None,
    session_id: str | None = None,
) -> PricingContext:
    """Run pricing end-to-end (same order as ``SequentialAgent`` ``pricing_pipeline``).

    ``user_id`` / ``session_id`` are accepted for API symmetry with future ADK session
    tracking; they do not alter execution today.
    """

    _ = (user_id, session_id)
    rid = request_id or str(uuid.uuid4())
    pc = _new_pricing_context(req, rid)
    pool = await get_db_pool()
    pc = await run_customer_insight(pc, pool)
    pc = await run_policy_load(pc)
    pc = run_pricing_decision(pc)
    pc = run_compliance(pc)
    pc = await run_explainability(pc)
    return pc


def pricing_context_to_recommend_response(
    pc: PricingContext,
) -> PricingRecommendResponse:
    """Map successful ``PricingContext`` to API body (requires ``final_rate``)."""

    if pc.final_rate is None or pc.base_rate is None:
        msg = "Cannot build recommend response without base_rate and final_rate"
        raise ValueError(msg)

    score = int(pc.relationship_score) if pc.relationship_score is not None else 0
    tier = pc.spread_tier or "UNKNOWN"
    spread = (
        pc.personalized_spread
        if pc.personalized_spread is not None
        else Decimal("0")
    )
    caps_flags = caps_trace_labels_to_flags(pc.caps_applied)

    return PricingRecommendResponse(
        customer_id=pc.customer_id,
        product=pc.product,
        tenor_months=pc.tenor_months,
        deposit_amount=pc.deposit_amount,
        base_rate=pc.base_rate,
        relationship_score=score,
        spread_tier=tier,
        personalized_spread=spread,
        final_rate=pc.final_rate,
        score_breakdown=pc.score_breakdown or None,
        reason_codes=list(pc.reason_codes),
        caps_applied=caps_flags,
        explanation=pc.explanation,
        request_id=pc.request_id,
        trace=list(pc.trace),
        next_best_action=pc.next_best_action,
    )


async def log_audit_from_context(pc: PricingContext) -> dict[str, Any] | None:
    """Append ``pricing_audit`` when pricing completed with a final rate."""

    if pc.final_rate is None or pc.base_rate is None:
        return None
    score = int(pc.relationship_score) if pc.relationship_score is not None else 0
    tier = pc.spread_tier or "UNKNOWN"
    spread = (
        pc.personalized_spread
        if pc.personalized_spread is not None
        else Decimal("0")
    )
    caps_flags = caps_trace_labels_to_flags(pc.caps_applied)
    pool = await get_db_pool()
    return await log_pricing_audit(
        pool,
        customer_id=pc.customer_id,
        product=pc.product,
        deposit_amount=pc.deposit_amount,
        base_rate=pc.base_rate,
        relationship_score=score,
        spread_tier=tier,
        personalized_spread=spread,
        final_rate=pc.final_rate,
        caps_applied=caps_flags,
        reason_codes=list(pc.reason_codes),
    )
