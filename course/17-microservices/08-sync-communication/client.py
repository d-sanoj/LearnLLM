"""An HTTP client with timeouts and tenacity-based retries for safe-to-retry failures."""

from __future__ import annotations

import httpx
from tenacity import (
    Retrying,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential_jitter,
)

RETRYABLE_STATUS = {429, 502, 503, 504}


class RetryableStatus(Exception):
    def __init__(self, response: httpx.Response) -> None:
        super().__init__(f"retryable status {response.status_code}")
        self.response = response


def is_retryable(exc: BaseException) -> bool:
    return isinstance(exc, RetryableStatus | httpx.TimeoutException | httpx.ConnectError)


def make_client(base_url: str, connect: float = 1.0, read: float = 5.0) -> httpx.Client:
    return httpx.Client(base_url=base_url, timeout=httpx.Timeout(read, connect=connect))


def get_json(
    client: httpx.Client, path: str, attempts: int = 3, max_wait: float = 2.0, initial: float = 0.1
) -> object:
    """GET with retries. Only idempotent methods are retried here."""
    for attempt in Retrying(
        stop=stop_after_attempt(attempts),
        wait=wait_exponential_jitter(initial=initial, max=max_wait),
        retry=retry_if_exception(is_retryable),
        reraise=True,
    ):
        with attempt:
            r = client.get(path)
            if r.status_code in RETRYABLE_STATUS:
                raise RetryableStatus(r)
            r.raise_for_status()
            return r.json()
    raise AssertionError("unreachable")
