# The OpenAI Python SDK

Module 07 · Calling LLM APIs · lesson 2 of 9

**Goal.** SDK client, messages, parameters and usage against the fake server; env-based config.

## Using the official SDK

The **openai** Python package wraps the HTTP API with typed request and response objects, retries and streaming helpers. Version **1.0** (6 November 2023) replaced the old module-level API (`openai.ChatCompletion.create`) with client objects (`OpenAI().chat.completions.create`); 2.x followed. Snippets from before 1.0 are everywhere online and do not work with current versions, so always check the version pinned in `requirements.txt`.

## Configuration through the environment

The client reads `OPENAI_API_KEY` and `OPENAI_BASE_URL` automatically. Pointing `base_url` at another OpenAI-compatible server (a gateway, vLLM, Ollama, Azure) is how teams switch providers without code changes. Keep the **model name in configuration** too (`LLM_MODEL` here): model names change far more often than code.

## What the SDK gives you

- Typed responses: `response.choices[0].message.content`, `response.usage.total_tokens`.
- Typed exceptions: `openai.AuthenticationError`, `RateLimitError`, `APIStatusError`, `APIConnectionError`.
- Built-in retries (`max_retries`, default 2) and timeouts (`timeout`).
- A pluggable `http_client`, which these tests use to connect the SDK to the in-process fake server.

## Code

`sdk_client.py` builds a client from settings (`make_client`), sends a prompt with an optional system message (`ask`) and returns the answer and token usage. Tests run against `fake_server.py` (the same fake as the previous lesson) through `httpx.Client(transport=...)`, check the typed error on a bad key, and confirm configuration comes from environment variables.

## Exercises

1. Set `max_retries=0` and observe the `RateLimitError` for a `RATE_LIMIT` prompt.
2. Add `timeout=5.0` and explain what happens when a provider hangs.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-openai-sdk
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- openai-python 1.0 (Nov 6 2023)
- Care: the openai SDK has already gone from 0.x to 1.x to 2.x: pin by day, never reuse old snippets.
