# Rate limiting

Module 19 · System Design for AI Services · lesson 6 of 12

**Goal.** Token bucket, leaky bucket and sliding window per tenant; Redis version using fakeredis.

## Protecting capacity and budgets

LLM capacity is expensive and shared, so every multi-tenant AI API needs limits, usually several at once: requests per minute, **tokens per minute** and spend per day, per API key or tenant.

| Algorithm | Behaviour |
|---|---|
| **Token bucket** (classic network traffic shaping, 1980s) | Bucket of capacity `B` refills at `r` per second; a request takes `cost` tokens. Allows bursts up to `B`, average rate `r`. |
| **Leaky bucket** (as a queue) | Requests drain at a constant rate; smooths bursts entirely. |
| **Fixed window** | Count per calendar minute; simple but allows 2× bursts at window edges. |
| **Sliding window log/counter** | Counts over the last `N` seconds; accurate, a bit more state. |

For LLM APIs the **cost is variable**: charge the bucket with estimated tokens up front (`prompt tokens + max_tokens`) and refund the difference when the response completes.

**Distributed limits** need shared state, usually Redis, with atomic updates so concurrent gateway replicas cannot both take the last token. Respond with `429 Too Many Requests` and a `Retry-After` header.

## Code

`limiters.py` implements token bucket (with variable cost and refunds), leaky bucket and sliding window log, all with injectable clocks and per-tenant state. `redis_limiter.py` implements a sliding window with a Redis sorted set inside a `MULTI/EXEC` transaction, tested with **fakeredis**. Tests cover bursts, refill, refunds, window edges, tenant isolation and the Redis version.

## Exercises

1. Implement the Redis token bucket as a Lua script and test it with fakeredis' Lua support.
2. Add a `Retry-After` calculation to each limiter.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-rate-limiting
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Token bucket (1980s)
