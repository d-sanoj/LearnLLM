# Service 3: AI triage service

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 7 of 18

**Goal.** Classify and summarise tickets through the LLM port; deterministic fake in tests.

## The service that calls the LLM

The triage service classifies a ticket (category and priority) and writes a one-line summary. It is the only service that talks to a language model, and it does so through the **LLM port** introduced in module 07 (`LLMClient.complete(messages) -> Completion`). That keeps the provider swappable and makes the service testable with a deterministic fake.

Design points:

- **Structured output with validation.** The prompt asks for JSON with fixed keys; the response is parsed and validated with Pydantic. Invalid JSON or unknown labels trigger one repair retry, then a safe fallback (`other` / `normal`), so a model hiccup never becomes a 500.
- **Bounded input.** The body is truncated before it goes into the prompt, which caps cost and latency.
- **503 when the provider is down.** Provider errors map to `503 Service Unavailable`, which the gateway and clients can retry later.
- **Deterministic fake** for tests and local runs: `KeywordFakeLLM` returns JSON based on keywords, and `ScriptedLLM` returns a fixed sequence of replies to exercise retries.

The API follows `contracts/triage.yaml` from lesson 4.

## Code

`triage/classifier.py` contains the port, the fakes, the prompt and `classify()`. `triage/app.py` exposes `POST /triage` and `/healthz`; `app_from_env()` uses the keyword fake unless a real adapter is configured. Tests cover valid output, repair after bad JSON, fallback after two bad replies, truncation and the 503 path.

## Exercises

1. Plug in the OpenAI-compatible adapter from module 07 behind an environment flag.
2. Add a confidence field and route low-confidence tickets to a human queue.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-triage-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LLM port (this course)
