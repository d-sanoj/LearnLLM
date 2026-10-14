# LLM gateway module

Module 23 · Capstone: AI Support Platform · lesson 8 of 22

**Goal.** Provider port with retries, cache, budgets and fakes for tests.

## One door to the models, inside the app

Module 07 built provider abstractions and module 21 a standalone gateway. The capstone keeps a compact **gateway module**, `llm.py`, so the rest of the code never talks to a provider directly:

- **`LLMProvider` port:** `complete()` and `stream()`. Adapters for hosted APIs implement it; tests use `FakeLLM`.
- **Retries with tenacity:** transient errors (timeouts, 429, 5xx) are retried with exponential backoff and jitter, a bounded number of times; then the next provider in the list is tried (**fallback**).
- **Cache:** deterministic requests (temperature 0) are cached by a hash of tenant, model and messages.
- **Budgets (NFR-5):** spend per tenant per day is computed from token usage and the price table and enforced before each call.
- **Usage records:** every call returns tokens, cost, the provider used and whether it was cached, for telemetry (lesson 12).

`FakeLLM` is more than a stub: by default it behaves like a careful extractive model. Given a prompt with numbered sources, it answers with the sentence from the best-matching source and cites it, or says it does not know. That makes end-to-end tests and the evaluation gate (lesson 11) meaningful offline. It can also be scripted to fail a number of times, to test retries and fallback.

## Exercises

1. Write an adapter for an OpenAI-compatible API (module 07) and run the Q&A tests against it behind an environment flag.
2. Add a per-tenant model allow-list.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LLM client (this course)
