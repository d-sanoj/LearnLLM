# Metrics with Prometheus

Module 12 · Evaluation & Observability · lesson 7 of 8

**Goal.** Latency histograms, token counters and a /metrics endpoint.

## Aggregates over time

Traces explain single requests; **metrics** answer "how is the system doing?" cheaply, over millions of requests. Prometheus (open-sourced by SoundCloud, 1.0 in 2016; the client libraries predate that) scrapes a `/metrics` endpoint in a text format and stores time series.

Metric types:

| Type | Example | Notes |
|---|---|---|
| **Counter** | `llm_tokens_total{model, direction}` | Only goes up; query with `rate()` |
| **Histogram** | `llm_request_seconds` with buckets | Percentiles via `histogram_quantile()`; choose buckets around your SLO |
| **Gauge** | `llm_inflight_requests` | Goes up and down |

**Label cardinality** is the classic mistake: labels such as `user_id` or the raw prompt create a new time series per value and can take down your monitoring. Keep labels to small, bounded sets (model, route, status class).

Useful LLM dashboards: request rate and error rate per route, p50/p95 latency, tokens per minute and estimated cost per model, cache hit rate, refusal rate.

## Code

`metrics_app.py` creates a FastAPI app with its own `CollectorRegistry` (so tests are isolated), a `/chat` endpoint backed by a fake model that records latency, tokens, in-flight requests and errors, and a `/metrics` endpoint returning the Prometheus text format. Tests call the endpoint, then parse `/metrics` to check counters, histogram counts, error labels and the absence of high-cardinality labels.

## Exercises

1. Add a `cost_usd_total` counter using the pricing table from module 07.
2. Write the PromQL for p95 latency per model over five minutes.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-metrics-prometheus
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Prometheus (2012, public 2015)
