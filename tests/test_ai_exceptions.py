import asyncio

import pytest

from app.ai.exceptions import (
    AIInvalidResponseError,
    AIProviderError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    AIRateLimitError,
    AIRequestRejectedError,
    provider_error_for_status,
    retry_with_backoff,
)


@pytest.fixture
def sleeps(monkeypatch) -> list[float]:
    recorded: list[float] = []

    async def fake_sleep(delay: float) -> None:
        recorded.append(delay)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    return recorded


def flaky(error: AIProviderError, failures: int):
    """Return an async callable that raises `error` `failures` times, then succeeds."""
    state = {"calls": 0}

    async def operation():
        state["calls"] += 1
        if state["calls"] <= failures:
            raise error
        return "success"

    operation.state = state
    return operation


@pytest.mark.asyncio
async def test_retries_transient_errors_with_exponential_backoff(sleeps):
    op = flaky(AIProviderUnavailableError("temporary"), failures=2)
    wrapped = retry_with_backoff(max_attempts=3, initial_delay=0.1, max_delay=1, jitter=False)(op)

    assert await wrapped() == "success"
    assert op.state["calls"] == 3
    assert sleeps == [0.1, 0.2]


@pytest.mark.asyncio
async def test_backoff_is_capped_by_max_delay(sleeps):
    op = flaky(AIProviderTimeoutError("slow"), failures=4)
    wrapped = retry_with_backoff(max_attempts=5, initial_delay=1, max_delay=3, jitter=False)(op)

    await wrapped()
    assert sleeps == [1, 2, 3, 3]


@pytest.mark.asyncio
async def test_gives_up_after_max_attempts(sleeps):
    op = flaky(AIRateLimitError("limited"), failures=10)
    wrapped = retry_with_backoff(max_attempts=3, jitter=False)(op)

    with pytest.raises(AIRateLimitError):
        await wrapped()
    assert op.state["calls"] == 3
    assert len(sleeps) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("error_cls", [AIRequestRejectedError, AIInvalidResponseError, AIProviderError])
async def test_non_retryable_errors_are_raised_immediately(sleeps, error_cls):
    op = flaky(error_cls("nope"), failures=1)

    with pytest.raises(error_cls):
        await retry_with_backoff()(op)()
    assert op.state["calls"] == 1
    assert sleeps == []


@pytest.mark.asyncio
async def test_unrelated_exceptions_are_not_retried(sleeps):
    calls = 0

    @retry_with_backoff()
    async def operation():
        nonlocal calls
        calls += 1
        raise KeyError("bug")

    with pytest.raises(KeyError):
        await operation()
    assert calls == 1


@pytest.mark.asyncio
async def test_retry_after_is_honoured_but_capped(sleeps):
    op = flaky(AIRateLimitError("limited", retry_after=5), failures=1)
    await retry_with_backoff(initial_delay=0.1, max_delay=4, jitter=False)(op)()
    assert sleeps == [4]


@pytest.mark.asyncio
async def test_jitter_stays_within_bounds(sleeps):
    op = flaky(AIProviderUnavailableError("temporary"), failures=3)
    await retry_with_backoff(max_attempts=4, initial_delay=1, max_delay=8)(op)()
    assert all(0 <= d <= cap for d, cap in zip(sleeps, [1, 2, 4]))


@pytest.mark.parametrize(
    "kwargs",
    [{"max_attempts": 0}, {"initial_delay": -1}, {"max_delay": -1}],
)
def test_invalid_settings_fail_at_decoration_time(kwargs):
    with pytest.raises(ValueError):
        retry_with_backoff(**kwargs)


@pytest.mark.parametrize(
    ("status", "expected", "retryable"),
    [
        (429, AIRateLimitError, True),
        (408, AIProviderTimeoutError, True),
        (504, AIProviderTimeoutError, True),
        (500, AIProviderUnavailableError, True),
        (503, AIProviderUnavailableError, True),
        (400, AIRequestRejectedError, False),
        (404, AIRequestRejectedError, False),
        (None, AIProviderError, False),
    ],
)
def test_status_mapping(status, expected, retryable):
    error = provider_error_for_status(status, "msg")
    assert type(error) is expected
    assert error.is_retryable is retryable