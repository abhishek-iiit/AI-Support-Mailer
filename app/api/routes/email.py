"""Email generation API routes."""

import time

import structlog
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models.request import EmailRequest
from app.models.response import EmailResponse, ErrorDetail, ErrorResponse
from app.services.email_service import EmailService
from app.utils.metrics import (
    EMAIL_GENERATION_DURATION_SECONDS,
    EMAIL_GENERATIONS_TOTAL,
    LLM_ERRORS_TOTAL,
)

router = APIRouter(prefix="/email", tags=["Email Generation"])
logger = structlog.get_logger(__name__)


def get_email_service(request: Request) -> EmailService:
    """Dependency that retrieves the EmailService from app state."""
    return request.app.state.email_service


@router.post(
    "/",
    response_model=EmailResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Generation failed"},
    },
    summary="Generate a customer support email response",
    description=(
        "Accepts a raw customer email or plain-text message, classifies the intent, "
        "selects an appropriate template, and generates a professional reply using Gemini."
    ),
)
async def generate_email(
    payload: EmailRequest,
    service: EmailService = Depends(get_email_service),
) -> EmailResponse:
    """Generate a customer support email response."""
    start = time.perf_counter()
    try:
        result = await service.generate(payload)
        duration = time.perf_counter() - start

        EMAIL_GENERATIONS_TOTAL.labels(intent=result.intent, status="success").inc()
        EMAIL_GENERATION_DURATION_SECONDS.observe(duration)

        return result

    except RuntimeError as exc:
        duration = time.perf_counter() - start
        LLM_ERRORS_TOTAL.inc()
        EMAIL_GENERATIONS_TOTAL.labels(intent="unknown", status="error").inc()
        EMAIL_GENERATION_DURATION_SECONDS.observe(duration)

        logger.error("email.generation.error", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorDetail(
                code="GENERATION_FAILED",
                message=str(exc),
            ).model_dump(),
        ) from exc
