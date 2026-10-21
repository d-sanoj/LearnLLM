# Rate limits, caching and queues

Module 23 · Capstone: AI Support Platform · lesson 13 of 22

**Goal.** Per-tenant limits, semantic cache and an ingestion job queue.

## Protecting the platform from itself and its users

Three system-design patterns from module 19, sized for the capstone:

- **Per-tenant rate limits:** a **token bucket** per tenant (`rate_limit_per_minute` from settings, with a burst allowance). The middleware identifies the tenant from the verified token (falling back to the client address), and over-limit requests get **429** with a `Retry-After` header. This protects latency for everyone (NFR-1) and the LLM budget (NFR-5).
- **Semantic cache:** many customers ask the same question in slightly different words. `SemanticCache` stores answers per tenant and returns a cached answer when a new question's embedding is very similar (cosine ≥ 0.95 by default) and the entry has not expired. It plugs into `QAService` through the cache hook from lesson 09. The threshold is deliberately strict: a wrong cache hit is a wrong answer.
- **Job queue:** ingestion runs as **jobs** with **idempotency keys** (a re-submitted job is not duplicated), bounded **retries** for transient errors, and a **dead-letter list** for jobs that keep failing, so one bad document does not block the rest. The in-process `JobQueue` has the same semantics as a Redis- or SQS-backed queue would.

## Exercises

1. Give the admin role a higher rate limit than customers.
2. Invalidate semantic-cache entries for a tenant when one of its documents is re-ingested.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- System design patterns (this course)
