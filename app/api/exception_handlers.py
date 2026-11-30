from fastapi import Request
from fastapi.responses import JSONResponse

from app.ai.exceptions import (
    AIInvalidResponseError,
    AIProviderError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    AIRateLimitError,
    AIRequestRejectedError,
)


def _http_status_for_error(exc: AIProviderError) -> int:
    if isinstance(exc, (AIRateLimitError, AIProviderUnavailableError)):
        return 503
    if isinstance(exc, AIProviderTimeoutError):
        return 504
    if isinstance(exc, (AIInvalidResponseError, AIRequestRejectedError)):
        return 502
    return 502


async def ai_provider_exception_handler(
    request: Request,
    exc: AIProviderError,
) -> JSONResponse:
    return JSONResponse(
        status_code=_http_status_for_error(exc),
        content={"detail": "AI provider request failed."},
    )
