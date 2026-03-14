"""Retry transient HTTP failures with jittered exponential backoff (tenacity)."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

import httpx
from tenacity import (
    RetryCallState,
    Retrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class TransientHTTPError(Exception):
    def __init__(self, status: int | None, retry_after: float | None = None) -> None:
        super().__init__(f"transient failure (status={status})")
        self.status = status
        self.retry_after = retry_after


class PermanentHTTPError(Exception):
    pass


def classify(response: httpx.Response) -> None:
    if response.status_code in RETRYABLE_STATUS:
        header = response.headers.get("retry-after")
        raise TransientHTTPError(response.status_code, float(header) if header else None)
    if response.status_code >= 400:
        raise PermanentHTTPError(f"{response.status_code}: {response.text[:200]}")


def make_wait(max_backoff: float = 30.0) -> Callable[[RetryCallState], float]:
    backoff = wait_random_exponential(multiplier=0.5, max=max_backoff)

    def wait(state: RetryCallState) -> float:
        exc = state.outcome.exception() if state.outcome else None
        server_hint = (
            exc.retry_after if isinstance(exc, TransientHTTPError) and exc.retry_after else 0.0
        )
        return max(server_hint, backoff(state))

    return wait


def make_policy(attempts: int = 4, sleep: Callable[[float], None] = time.sleep) -> Retrying:
    return Retrying(
        stop=stop_after_attempt(attempts),
        wait=make_wait(),
        retry=retry_if_exception_type(TransientHTTPError),
        sleep=sleep,
        reraise=True,
    )


def post_json(
    client: httpx.Client, url: str, payload: dict[str, Any], policy: Retrying
) -> dict[str, Any]:
    def once() -> dict[str, Any]:
        try:
            response = client.post(url, json=payload, timeout=httpx.Timeout(10.0, connect=3.0))
        except (httpx.TimeoutException, httpx.ConnectError) as exc:
            raise TransientHTTPError(None) from exc
        classify(response)
        result: dict[str, Any] = response.json()
        return result

    return policy(once)
