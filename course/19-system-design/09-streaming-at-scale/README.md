# Streaming at scale

Module 19 · System Design for AI Services · lesson 9 of 12

**Goal.** SSE vs WebSocket, backpressure and timeouts with a load generator.

## Holding thousands of streams open

Streaming LLM output improves perceived latency, but each stream is a long-lived connection.

| | Server-Sent Events (SSE) | WebSocket (RFC 6455, December 2011) |
|---|---|---|
| Direction | Server → client | Both ways |
| Transport | Plain HTTP response (`text/event-stream`) | Upgraded TCP connection |
| Proxies, auth, HTTP/2 | Works like any HTTP request | Needs upgrade support end to end |
| Reconnect | Built in (`Last-Event-ID`) | Application's job |
| Fit | Token streaming to browsers | Interactive sessions, voice, collaborative editing |

For chat-style token streaming, SSE is usually enough.

**At scale:**

- **Async servers** hold many idle connections cheaply; never block the event loop.
- **Backpressure:** if a client reads slowly, buffer a bounded number of chunks per stream; when the buffer is full, slow the producer or drop the client rather than growing memory.
- **Timeouts:** a total stream deadline and an idle timeout (no token for N seconds → send an error event and close).
- **Heartbeats** (comment lines) keep proxies from closing idle connections during long tool calls.
- **Cancellation:** when the client disconnects, cancel the upstream generation so you stop paying for tokens nobody reads.
- **Limits:** cap concurrent streams per tenant.

## Code

`stream_gateway.py` is a FastAPI SSE endpoint that relays tokens from an async generator through a bounded per-stream queue, with an idle timeout, a total deadline, a concurrency limit per tenant and upstream cancellation. It also contains a tiny ASGI driver (`asgi_get`) and a load generator built on it. The driver exists because `httpx.ASGITransport` collects the whole response body before returning, which hides streaming behaviour and cannot simulate a client disconnecting. Tests (AnyIO) cover the event format, idle timeout, the concurrency limit (`429`), upstream cancellation on disconnect and a 50-stream load run.

## Exercises

1. Add heartbeat comments every 2 seconds when no token arrives.
2. Support `Last-Event-ID` to resume a stream after reconnecting.

## Run it

```bash
cd course/19-system-design
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 09-streaming-at-scale
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- WebSocket RFC 6455 (Dec 2011)
