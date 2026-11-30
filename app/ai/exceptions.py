import asyncio
import random
from collections.abc import Awaitable, Callable
from functools import wraps
from typing import ClassVar, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


class AIProviderError(Exception):
    """Base exception for AI provider failures."""

    is_retryable: ClassVar[bool] = False

    def __init__(self, message: str, *, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after  # seconds, e.g. from a Retry-After header


class AIRateLimitError(AIProviderError):
    """Provider rate limit exceeded."""

    is_retryable = True


class AIProviderUnavailableError(AIProviderError):
    """Provider temporarily unavailable."""

    is_retryable = True


class AIProviderTimeoutError(AIProviderError):
    """Provider request timed out."""

    is_retryable = True


class AIInvalidResponseError(AIProviderError):
    """Provider returned an invalid or unusable response."""


class AIRequestRejectedError(AIProviderError):
    """Provider rejected the request."""


def retry_with_backoff(
    *,
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 8.0,
    jitter: bool = True,
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Retry an async function on retryable AIProviderErrors with exponential backoff."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    if initial_delay < 0 or max_delay < 0:
        raise ValueError("retry delays cannot be negative")

    def compute_delay(retry_number: int, exc: AIProviderError) -> float:
        delay = min(initial_delay * 2**retry_number, max_delay)
        if jitter:
            delay = random.uniform(0, delay)
        if exc.retry_after is not None:
            delay = max(delay, min(exc.retry_after, max_delay))
        return delay

    def decorate(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @wraps(func)
        async def wrapped(*args: P.args, **kwargs: P.kwargs) -> R:
            for retry_number in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except AIProviderError as exc:
                    is_last_attempt = retry_number == max_attempts - 1
                    if not exc.is_retryable or is_last_attempt:
                        raise
                    await asyncio.sleep(compute_delay(retry_number, exc))
            raise AssertionError("unreachable")  # keeps type checkers happy

        return wrapped

    return decorate


def provider_error_for_status(
    status_code: int | None,
    message: str,
    *,
    retry_after: float | None = None,
) -> AIProviderError:
    """Map an HTTP status from a provider API to a typed provider error."""
    if status_code == 429:
        error_cls = AIRateLimitError
    elif status_code in (408, 504):
        error_cls = AIProviderTimeoutError
    elif status_code is not None and status_code >= 500:
        error_cls = AIProviderUnavailableError
    elif status_code is not None and 400 <= status_code < 500:
        error_cls = AIRequestRejectedError
    else:
        error_cls = AIProviderError
    return error_cls(message, retry_after=retry_after)