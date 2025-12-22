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
