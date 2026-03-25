# An LLM-backed endpoint

Module 08 · Building APIs with FastAPI · lesson 5 of 12

**Goal.** POST /v1/chat using the provider port from the LLM API module, with fake adapter in tests.

## Putting a model behind your own API

Clients should not call model providers directly: your API adds authentication, validation, prompt management, logging, cost control and the freedom to change providers. This lesson exposes `POST /v1/chat` backed by the **LLMClient port** from module 07.

Design points:

- **Request model**: the client sends a message and optional history; the server owns the system prompt and model choice. Never let clients set arbitrary system prompts on a production endpoint.
- **Response model**: answer text, token usage and a request ID for support.
- **Dependency**: the LLM client comes from a dependency, so tests use a fake and production uses configuration.
- **Errors**: provider failures become **502 Bad Gateway** (our upstream failed) or **504** on timeout, with a stable error body; never leak provider error text verbatim.
- **Limits**: maximum message length and history size, validated by Pydantic.

## Code

`app/chat.py` contains the port, a fake client, request and response schemas and a `ChatService` that assembles messages with the server-side system prompt. `app/main.py` wires the route. Tests override the client dependency with a fake that records calls (to assert the system prompt and history were sent) and with a failing fake (to assert the 502 mapping).

## Exercises

1. Add a `max_tokens` field with server-side bounds.
2. Return the prompt template version in the response.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-llm-endpoint
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LLM client port (this course)
