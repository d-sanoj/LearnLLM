# Synchronous calls and circuit breakers

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 8 of 18

**Goal.** HTTP clients with timeouts, retries and a circuit breaker implemented from scratch.

## Calling another service safely

Every synchronous call between services can be slow, fail, or fail partially. Three tools make callers resilient:

1. **Timeouts** on every call, split into connect and read. A missing timeout turns one slow dependency into exhausted worker threads everywhere.
2. **Retries with exponential backoff and jitter**, only for errors that are safe to retry: connection errors, timeouts, `502/503/504` and `429` (respecting `Retry-After`). Never blindly retry non-idempotent requests (a `POST` that creates something) unless it carries an idempotency key (lesson 11). Cap the total attempts.
3. **Circuit breaker** (Michael Nygard, *Release It!*, 2007; described by Martin Fowler in 2014): after repeated failures, stop calling for a while and fail fast. States: **closed** (normal), **open** (reject immediately), **half-open** (let a trial request through; success closes, failure re-opens).

Retries and breakers interact: retries happen *inside* one breaker-protected call, and a breaker that is open should not be retried at all.

## Code

`client.py` builds an `httpx.Client` with explicit timeouts and a retry policy using **tenacity** (exponential backoff with jitter, retry only on retryable errors, maximum attempts). `breaker.py` implements the circuit breaker from scratch with an injectable clock. Tests use `pytest-httpx` to script responses: retry on 503 then succeed, no retry on 400, give up after the limit, and the breaker's state transitions.

## Exercises

1. Honour `Retry-After` on 429 responses.
2. Add a bulkhead: limit concurrent calls to one dependency with a semaphore.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-sync-communication
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Circuit Breaker (Nygard, 2007; Fowler, 2014)
