"""Exception hierarchy, a timer context manager and a retry decorator."""

from __future__ import annotations

import functools
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any


class AppError(Exception):
    """Base class for errors raised by this application."""


class TransientError(AppError):
    """May succeed if tried again (timeout, rate limit)."""


class PermanentError(AppError):
    """Will not succeed on retry (bad input, auth failure)."""


class Elapsed:
    seconds: float = 0.0


@contextmanager
def timer() -> Iterator[Elapsed]:
    elapsed = Elapsed()
    start = time.perf_counter()
    try:
        yield elapsed
    finally:
        elapsed.seconds = time.perf_counter() - start


def retry(
    attempts: int = 3,
    base_delay: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except TransientError as exc:
                    if attempt == attempts:
                        exc.add_note(f"gave up after {attempts} attempts")
                        raise
                    sleep(base_delay * 2 ** (attempt - 1))

        return wrapper

    return decorator
