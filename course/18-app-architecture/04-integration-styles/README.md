# Integration and API styles

Module 18 · Architecture Design for an App Service · lesson 4 of 6

**Goal.** REST, gRPC, GraphQL, webhooks and event streams, with a chooser.

## How the pieces talk

| Style | Shape | Good for | Watch out for |
|---|---|---|---|
| **REST/JSON over HTTP** | Resources and verbs, OpenAPI contracts | Public and partner APIs, CRUD, broad tooling | Chatty clients, over/under-fetching |
| **gRPC** (open-sourced February 2015) | Protobuf contracts, HTTP/2, streaming both ways | Internal low-latency service calls, streaming tokens between services | Browser support needs a proxy; binary payloads are harder to debug |
| **GraphQL** (specification published September 2015) | One endpoint, client chooses fields | Front ends aggregating many resources | Caching, query cost limits, authorization per field |
| **Webhooks** | Provider POSTs events to a consumer URL | Notifying third parties (ticket resolved) | Retries, signatures (HMAC), replay protection |
| **Event streams** | Publish/subscribe through a broker | Decoupled internal reactions, audit trails | Eventual consistency, schema evolution |

**Synchronous vs asynchronous** is the first question: does the caller need the answer now to continue? If not, prefer an event or a job queue, which also absorbs LLM latency spikes.

For **streaming LLM output** to browsers, Server-Sent Events over HTTP are the common choice (module 08); gRPC streams fit service-to-service streaming. `grpc_notes.md` shows the triage contract written as a protobuf service for comparison with the OpenAPI version from module 17.

## Code

`styles_table.py` encodes the table plus a `choose()` function that takes interaction requirements (consumer type, sync need, streaming, fan-out, third party) and returns a recommended style with reasons. Tests cover typical interactions in the platform.

## Exercises

1. Add "message queue (point-to-point)" as distinct from pub/sub event streams and update `choose()`.
2. Write the webhook signature verification for a `ticket.resolved` event.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-integration-styles
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- gRPC open source (Feb 2015), GraphQL (Sep 2015)
