"""A circuit breaker implemented from scratch."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


class CircuitOpen(RuntimeError):
    pass


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        reset_timeout: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.failure_threshold, self.reset_timeout, self.clock = (
            failure_threshold,
            reset_timeout,
            clock,
        )
        self.failures = 0
        self.opened_at: float | None = None

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        if self.clock() - self.opened_at >= self.reset_timeout:
            return "half_open"
        return "open"

    def call(self, fn: Callable[[], T]) -> T:
        state = self.state
        if state == "open":
            raise CircuitOpen("circuit open: failing fast")
        try:
            result = fn()
        except Exception:
            self._failure(trial=state == "half_open")
            raise
        self.failures, self.opened_at = 0, None
        return result

    def _failure(self, trial: bool) -> None:
        self.failures += 1
        if trial or self.failures >= self.failure_threshold:
            self.opened_at = self.clock()
