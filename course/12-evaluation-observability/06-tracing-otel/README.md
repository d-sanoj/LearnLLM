# Tracing with OpenTelemetry

Module 12 · Evaluation & Observability · lesson 6 of 8

**Goal.** Spans for retrieval and generation, attributes and in-memory exporters.

## Seeing inside one request

A RAG or agent request fans out into retrieval, reranking, one or more model calls and tool calls. When it is slow or wrong you need to see *which* step. **Distributed tracing** records each step as a **span** (name, start, end, attributes, status) linked into a tree by trace and parent IDs.

**OpenTelemetry** (formed in 2019 by merging OpenTracing and OpenCensus) is the vendor-neutral standard: instrument once with the API, export to any backend (Jaeger, Tempo, Honeycomb, Langfuse, cloud vendors) through the SDK.

What to record on LLM spans:

- model name, token counts (input and output), finish reason, latency,
- retrieval: query, number of hits, top score, document IDs,
- errors with `span.record_exception` and an error status.

OpenTelemetry has **GenAI semantic conventions** (attribute names such as `gen_ai.request.model` and `gen_ai.usage.input_tokens`). They are still evolving, so keep attribute names in one place (`ATTR` in the code) and treat them as configuration.

**Never** put raw prompts, documents or user data in span attributes by default: traces are widely accessible and long-lived. Log hashes or lengths, or gate content capture behind a flag.

## Code

`tracing.py` builds a `TracerProvider` with an in-memory exporter (a console or OTLP exporter in production), and a traced RAG pipeline: a parent `rag.request` span with `rag.retrieve` and `llm.generate` children carrying token and retrieval attributes. Tests read the finished spans and check the tree structure, attributes, error recording and that the question text is not recorded unless enabled.

## Exercises

1. Export to a local Jaeger container with the OTLP exporter.
2. Add a span event for each retrieved document ID.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-tracing-otel
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OpenTelemetry (May 2019)
- Care: GenAI semantic conventions are still evolving: treat attribute names as config.
