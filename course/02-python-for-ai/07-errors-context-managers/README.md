# Errors and context managers

Module 02 · Python for AI Engineering · lesson 7 of 7

**Goal.** Custom exception hierarchy, context managers, retry-safe cleanup, ExceptionGroup.

## Fail clearly, clean up reliably

Production AI systems fail in many ways: timeouts, rate limits, malformed output. Good error handling makes failures **specific**, **recoverable where sensible** and **visible**.

- **Custom exceptions** form a small hierarchy rooted in one base class, so callers can catch "anything from this library" or one precise case.
- **Exception chaining** (`raise X from error`, Python 3, 2008) keeps the original cause.
- **Context managers** (`with`, Python 2.5, 2006; `contextlib.contextmanager`) guarantee cleanup: close files, release locks, stop timers.
- **Retry with backoff** handles transient errors. Retry only errors that can succeed later, never validation errors.
- Never write a bare `except:`; catch what you can handle.
- Python 3.11 (October 2022) added `ExceptionGroup` and `add_note()`.

## Code

`resilience.py` has an exception hierarchy (`AppError`, `TransientError`, `PermanentError`), a `timer` context manager that records elapsed time even when the body raises, and a `retry` decorator that retries `TransientError` with exponential backoff and an injectable sleep function, so tests run instantly.

Later lessons use the `tenacity` library for the same job; understanding this version first makes its options obvious.

## Exercises

1. Add jitter to the backoff and test it with a fixed seed.
2. Make `retry` accept a tuple of retryable exception types.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-errors-context-managers
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- with statement (PEP 343, 2006), ExceptionGroup (3.11, Oct 2022)
