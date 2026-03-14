# Streaming responses

Module 07 · Calling LLM APIs · lesson 3 of 9

**Goal.** Server-sent events, chunk assembly, async iteration and first-token latency.

## Show the answer as it is written

Generating a long answer takes seconds. **Streaming** sends tokens as they are produced, so the user sees the first words almost immediately. Perceived latency is dominated by **time to first token (TTFT)**, not total time.

## Server-sent events

Chat APIs stream with **Server-Sent Events (SSE)**, standardised in HTML5 (W3C Recommendation, February 2015): a long-lived HTTP response with `Content-Type: text/event-stream`, made of events separated by blank lines:

```text
data: {"choices":[{"delta":{"content":"Hel"}}]}

data: {"choices":[{"delta":{"content":"lo"}}]}

data: [DONE]
```

Each chunk carries a **delta**; the client concatenates them. The final chunk has a `finish_reason`. SSE is one-way (server to client) and works through ordinary HTTP infrastructure, which is why it won over WebSockets for this use.

## Code

`streaming.py` has three parts:

1. `parse_sse(lines)`: a minimal SSE parser (handles multi-line `data:` fields, comments and the `[DONE]` sentinel), to demystify the format.
2. `stream_answer(client, prompt)`: uses the OpenAI SDK with `stream=True`, assembles deltas and measures TTFT and total time.
3. `astream_answer(...)`: the same with `AsyncOpenAI`, yielding text pieces as an async iterator, which is how you would feed a web response (module 08).

Tests run against the in-process fake server.

## Exercises

1. Print pieces as they arrive with `flush=True` in a small CLI.
2. Cancel the stream after 5 pieces and make sure the HTTP connection is closed.

## Run it

```bash
cd course/07-llm-apis
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-streaming-sse
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SSE in HTML5 (W3C, 2015)
