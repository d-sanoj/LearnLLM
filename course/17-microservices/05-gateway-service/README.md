# Service 1: API gateway

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 5 of 18

**Goal.** Routing, auth pass-through and aggregation in a gateway service.

## One front door

The **API gateway** pattern (popularised around 2014 alongside microservices) gives clients a single entry point that:

- **Routes** `/api/tickets/...` to the tickets service and `/api/triage` to triage.
- **Passes authentication through:** the gateway rejects requests without a bearer token and forwards the `Authorization` header so each service still verifies the token itself (defence in depth, module 16).
- **Aggregates:** `POST /api/tickets/{id}/triage` fetches the ticket, asks triage for a classification and patches the ticket, so the client makes one call instead of three.
- **Propagates a request id** (`X-Request-ID`) for tracing across services.
- **Maps downstream failures:** a timeout or connection error becomes `502`/`504` with a clear message, never a hanging client.

Keep business logic out of the gateway; it should stay thin.

## Code

`gateway/routes.py` holds the route table and the header rules. `gateway/app.py` builds the FastAPI app around one shared `httpx.AsyncClient`, injectable so tests can use `httpx.MockTransport` instead of real services. `app_from_env()` reads `TICKETS_URL` and `TRIAGE_URL` for running it as a process (lesson 15). Tests check routing, header forwarding, missing auth, aggregation and failure mapping.

## Exercises

1. Add a per-client rate limit at the gateway.
2. Add `GET /api/dashboard` that aggregates ticket counts per status.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-gateway-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- API Gateway pattern (2014)
