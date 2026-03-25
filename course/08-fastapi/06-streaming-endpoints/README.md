# Streaming endpoints

Module 08 · Building APIs with FastAPI · lesson 6 of 12

**Goal.** StreamingResponse and SSE for token streams, client disconnect handling.

## Streaming from your API to the browser

Module 07 consumed a provider's stream. Now your API must **produce** one, so users see the answer as it is generated.

Options in FastAPI:

- `StreamingResponse` with an async generator: send raw chunks.
- **Server-Sent Events** (`text/event-stream`): each chunk is a `data:` event, the browser's `EventSource` API and most HTTP clients understand it. The `sse-starlette` package provides `EventSourceResponse`, which adds keep-alive pings and proper headers.

Production concerns:

- **Client disconnects**: stop generating (and stop paying the provider) when the user closes the page. Check `await request.is_disconnected()` or rely on cancellation of the generator.
- **Errors mid-stream**: the status code (200) has already been sent, so report failures as a final `event: error` message.
- **Proxies** may buffer responses; disable buffering (`X-Accel-Buffering: no` for nginx) and send periodic pings.
- A final `event: done` (or `[DONE]`) tells the client the answer is complete.

## Code

`app/stream.py` defines a fake token generator, an SSE formatting helper, and two endpoints: `/v1/stream/raw` (plain `StreamingResponse`) and `/v1/stream/sse` (SSE with `done` and `error` events). Tests read streams with `TestClient.stream()` and parse the events, including the error path.

## Exercises

1. Add an `id:` field to each event so clients can resume.
2. Measure time-to-first-byte with a real uvicorn server and `curl -N`.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-streaming-endpoints
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SSE (2015)
