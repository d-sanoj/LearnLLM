# 07 · Calling LLM APIs

Production-grade LLM API clients with retries, streaming and provider abstraction. Real keys are optional; tests use fake servers.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-03-13T16:22:33Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Anatomy of an LLM API call](01-api-anatomy/) | Chat Completions API (Mar 2023) |
| 02 | [The OpenAI Python SDK](02-openai-sdk/) | openai-python 1.0 (Nov 6 2023) |
| 03 | [Streaming responses](03-streaming-sse/) | SSE in HTML5 (W3C, 2015) |
| 04 | [Tool and function calling](04-tool-calling-api/) | Function calling (Jun 13 2023) |
| 05 | [Structured outputs with Pydantic](05-structured-outputs-api/) | Structured Outputs (Aug 6 2024) |
| 06 | [Retries, timeouts and backoff](06-retries-timeouts/) | AWS backoff and jitter (Mar 2015), tenacity (2016) |
| 07 | [Token and cost accounting](07-token-cost-accounting/) | tiktoken (Dec 2022) |
| 08 | [Provider abstraction](08-provider-abstraction/) | Anthropic Messages API (2024), Ollama (2023) |
| 09 | [Caching LLM calls](09-llm-caching/) | Prompt caching in the OpenAI API (Oct 1 2024) |
