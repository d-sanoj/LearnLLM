# Anatomy of an LLM API call

Module 07 · Calling LLM APIs · lesson 1 of 9

**Goal.** HTTP, JSON, auth headers and error codes with raw httpx against a local fake chat server.

## What actually goes over the wire

Every LLM SDK is a thin layer over HTTP. Knowing the raw request makes SDK errors, proxies, gateways and new providers easy to understand. The Chat Completions shape (OpenAI, March 2023) has become a de facto standard that many providers and local servers (vLLM, Ollama, LM Studio) also accept.

```http
POST /v1/chat/completions
Authorization: Bearer <API key>
Content-Type: application/json

{"model": "...", "messages": [{"role": "user", "content": "Hi"}], "temperature": 0.2}
```

The response contains `choices[0].message`, a `finish_reason` (`stop`, `length`, `tool_calls`, ...) and `usage` with prompt and completion token counts.

## Status codes you must handle

| Code | Meaning | Action |
| --- | --- | --- |
| 400 | bad request (invalid parameters, context too long) | fix the request; do not retry |
| 401 / 403 | bad or missing key, no permission | fail loudly; check configuration |
| 404 | wrong URL or unknown model | fix configuration |
| 429 | rate limit or quota | back off and retry, honouring `Retry-After` |
| 5xx | provider error | retry with backoff |

## Code

- `fake_server.py`: an in-process fake of a chat completions server plugged into httpx with `MockTransport`. It checks the API key and simulates rate limits, server errors, tool calls and streaming. Later lessons in this module reuse a copy, so no lesson needs a real key or the network.
- `raw_http.py`: `chat()` posts a request with httpx, maps error statuses to specific exceptions (`AuthError`, `RateLimited` with `retry_after`, `ProviderError`) and returns the text and usage.

Never hard-code API keys; read them from the environment (module 03) and never log them.

## Exercises

1. Add a `max_tokens` parameter and handle a `finish_reason` of `length`.
2. Point `chat()` at a local Ollama server's OpenAI-compatible endpoint, if you have one.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-api-anatomy
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Chat Completions API (Mar 2023)
