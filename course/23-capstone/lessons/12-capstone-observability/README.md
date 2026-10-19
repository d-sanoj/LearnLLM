# Observability

Module 23 · Capstone: AI Support Platform · lesson 12 of 22

**Goal.** Structured logs, traces and Prometheus metrics.

## Seeing what the platform does

`telemetry.py` applies module 12's three pillars to the capstone:

- **Structured logs with structlog:** JSON lines with timestamp, level, event and bound context (request id, tenant, route). A **redaction processor** masks email addresses and bearer tokens before anything is written (NFR-4).
- **Traces with the OpenTelemetry SDK:** one span per request (`http.route`, `http.status_code`, tenant) with child spans where useful. Tests use the SDK's `InMemorySpanExporter`; production exports OTLP to a collector.
- **Metrics with prometheus-client:** `sp_requests_total{route,status}`, `sp_request_seconds{route}` (histogram) and `sp_llm_tokens_total{tenant,kind}`, exposed at `GET /metrics`. Each app gets its own `CollectorRegistry`, so tests never collide.

`install(app, telemetry)` adds a middleware that times each request, records the metrics and span, logs one line per request and sets an `x-request-id` header. The app version for this lesson calls it from `create_app()`.

Route labels use the **route template** (`/tickets`), never the raw path, to keep metric cardinality bounded.

## Exercises

1. Record LLM latency and cost as span attributes from `LLMClient.usage`.
2. Add an alert rule (module 21) on the p95 of `sp_request_seconds` for `/ask`.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OpenTelemetry, Prometheus (2019, 2015)
