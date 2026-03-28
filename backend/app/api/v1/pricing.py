"""Pricing recommendation HTTP surface (ADK + LiteLLM + deterministic pipeline)."""

from __future__ import annotations

import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.models.pricing import PricingRecommendRequest, PricingRecommendResponse
from app.services.pricing_adk_runner import (
    log_audit_from_context,
    pricing_context_to_recommend_response,
    run_pricing_adk,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/recommend",
    response_model=PricingRecommendResponse,
    responses={
        400: {"description": "Customer or policy not found"},
        500: {"description": "Pipeline did not produce a priced outcome"},
    },
)
async def recommend_pricing(
    body: PricingRecommendRequest,
) -> PricingRecommendResponse | JSONResponse:
    """Run orchestrator → sequential pipeline; return structured outcome + trace."""

    pc = await run_pricing_adk(
        body,
        user_id=body.user_id,
        session_id=body.session_id,
    )

    if pc.insight_error_code == "CUSTOMER_NOT_FOUND":
        return JSONResponse(
            status_code=400,
            content={
                "error": "Customer not found.",
                "code": "CUSTOMER_NOT_FOUND",
            },
        )
    if pc.policy_error_code == "POLICY_NOT_FOUND":
        return JSONResponse(
            status_code=400,
            content={
                "error": "Pricing policy not found for product and tenor.",
                "code": "POLICY_NOT_FOUND",
            },
        )

    if pc.final_rate is None:
        logger.error(
            "Pricing pipeline finished without final_rate: insight=%s policy=%s "
            "decision=%s compliance=%s",
            pc.insight_error_code,
            pc.policy_error_code,
            pc.decision_error_code,
            pc.compliance_error_code,
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": "Pricing pipeline did not produce a final rate.",
                "code": "PRICING_PIPELINE_FAILED",
                "trace": pc.trace,
            },
        )

    try:
        await log_audit_from_context(pc)
    except Exception:
        logger.exception(
            "pricing_audit append failed for customer_id=%s",
            pc.customer_id,
        )

    return pricing_context_to_recommend_response(pc)
