# Retries, timeouts and backoff

Module 07 · Calling LLM APIs · lesson 6 of 9

**Goal.** Exponential backoff with jitter, timeouts, 429 and 5xx handling with tenacity.

## Failing well against a remote service

Remote APIs fail: rate limits, overloaded servers, dropped connections, slow responses. A production client needs:

- **Timeouts** on every call. Without one, a hung connection blocks a worker forever.
- **Retries only for transient errors**: 429, 500, 502, 503, 504, connection errors and timeouts. Never retry 400 or 401; they will fail again.
- **Exponential backoff with jitter**. AWS's article "Exponential Backoff And Jitter" (Marc Brooker, March 2015) showed that adding randomness prevents many clients retrying in lock-step and overwhelming a recovering service.
- **Respect `Retry-After`** when the server sends it.
- **A cap** on attempts and total time, then a clear error.
- **Idempotency**: retrying a request must not cause a double effect (module 17).

## tenacity

**tenacity** (2016, a maintained fork of the older `retrying` library) expresses all of this declaratively: `stop_after_attempt`, `wait_random_exponential`, `retry_if_exception`, plus hooks for logging. The OpenAI SDK has its own built-in retries; when you use those, do not stack another retry layer on top without thinking about the multiplied attempts.

## Code

`resilience.py` builds a `Retrying` policy that retries only `TransientHTTPError`, waits for the larger of the server's `Retry-After` and a jittered exponential backoff, and stops after a set number of attempts. `post_json()` classifies responses and enforces an httpx timeout. Tests use **respx** to script responses (429, then 503, then 200), inject a fake `sleep` to capture waits instantly, and check that 400 is not retried and that timeouts are.

## Exercises

1. Add a `before_sleep` hook that logs each retry with the attempt number.
2. Add an overall deadline of 10 seconds with `stop_after_delay`.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-retries-timeouts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- AWS backoff and jitter (Mar 2015), tenacity (2016)
