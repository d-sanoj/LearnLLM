# Reliability patterns

Module 19 · System Design for AI Services · lesson 10 of 12

**Goal.** Timeouts, bulkheads, fallbacks across providers, graceful degradation and a Locust load test.

## Staying useful when parts fail

Google's *Site Reliability Engineering* book (2016) made SLOs, error budgets and graceful degradation mainstream. For LLM services the failure modes are familiar (timeouts, overload) plus some new ones (provider outages, rate limits, quality regressions).

Patterns, from inside out:

- **Timeouts everywhere**, with a total deadline per request that is split across steps (retrieval gets 300 ms, the model gets the rest).
- **Bulkheads:** separate concurrency pools per dependency or per tenant, so a slow provider cannot consume every worker. (Named after ship compartments.)
- **Fallback chains across providers or models:** primary model → secondary provider → smaller/cheaper model → cached or canned answer. Each step is a trade between quality and availability, so record which tier answered.
- **Graceful degradation:** turn off non-essential features under stress (skip reranking, shorter context, no streaming summaries) instead of failing everything.
- **Load shedding:** reject early (`503` + `Retry-After`) when queues are long, preferring low-priority traffic.

**Load testing** checks these under realistic traffic. **Locust** describes users in Python; `locustfile.py` here models a mix of chat and ticket-listing users against the gateway. Run it locally against a running service (`locust -f locustfile.py --host http://localhost:8080`); the tests only check that the file is well-formed, since starting load generators inside a unit test run would be slow and flaky.

## Code

`reliability.py` provides a deadline object, an async bulkhead (semaphore with a bounded wait), a fallback chain that tries providers in order within the deadline and reports the tier used, and a degradation policy that turns features off as load rises. Tests (AnyIO) cover each, including a provider that hangs.

## Exercises

1. Add hedged requests: if the primary has not answered in p95 time, send the same request to the secondary and take the first answer.
2. Run the Locust file against the lesson 15 end-to-end platform from module 17 and find the throughput where p95 crosses 1 s.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-reliability-patterns
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SRE practices (2016)
