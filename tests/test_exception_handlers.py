import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.ai.exceptions import (
    AIInvalidResponseError,
    AIProviderError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    AIRateLimitError,
    AIRequestRejectedError,
)
from app.api.exception_handlers import ai_provider_exception_handler


@pytest.mark.parametrize(
    ("exception_type", "expected_status"),
    [
        (AIRateLimitError, 503),
        (AIProviderUnavailableError, 503),
        (AIProviderTimeoutError, 504),
        (AIInvalidResponseError, 502),
        (AIRequestRejectedError, 502),
        (AIProviderError, 502),
    ],
)
def test_ai_provider_errors_return_sanitized_http_responses(
    exception_type,
    expected_status,
):
    test_app = FastAPI()
    test_app.add_exception_handler(
        AIProviderError,
        ai_provider_exception_handler,
    )

    @test_app.get("/test")
    async def raise_provider_error():
        raise exception_type("private provider details and API key")

    with TestClient(test_app) as client:
        response = client.get("/test")

    assert response.status_code == expected_status
    assert response.json() == {"detail": "AI provider request failed."}
    assert "private provider details" not in response.text
    assert "API key" not in response.text
