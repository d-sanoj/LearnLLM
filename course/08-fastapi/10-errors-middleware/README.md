# Errors, middleware and request IDs

Module 08 · Building APIs with FastAPI · lesson 10 of 12

**Goal.** Exception handlers, problem-details responses, request-id middleware, CORS.

## Consistent errors and cross-cutting concerns

Clients need errors they can handle programmatically. **RFC 9457 "Problem Details for HTTP APIs"** (July 2023, replacing RFC 7807 from 2016) defines a standard JSON body with media type `application/problem+json`:

```json
{"type": "https://errors.example.com/ticket-closed", "title": "Ticket is closed",
 "status": 409, "detail": "Ticket 42 was closed on 2026-03-01", "instance": "/tickets/42"}
```

Extra members (such as `request_id` or a list of validation `errors`) are allowed.

## Exception handlers

Raise **domain exceptions** in services (`TicketNotFound`, `TicketClosed`) and map them to HTTP in one place with `app.exception_handler`. Services stay free of HTTP, and every endpoint reports errors the same way. Override the handler for `RequestValidationError` so 422s use the same format. Return a generic 500 for unexpected exceptions, logging the details server-side only.

## Middleware

Middleware wraps every request: ideal for cross-cutting concerns.

- **Request ID**: read `X-Request-ID` or generate one, store it, return it in the response and include it in errors and logs.
- **Timing**: add a `Server-Timing` or log latency.
- **CORS** (`CORSMiddleware`): allow browsers from specific origins to call the API. Never combine `allow_origins=["*"]` with credentials.

## Code

`app/errors.py` defines the domain exceptions, a `problem()` helper and handler registration. `app/middleware.py` adds the request-ID middleware and CORS. Tests check problem bodies for 404, 409, 422 and 500, the request ID round trip and CORS preflight headers.

## Exercises

1. Add a `type` URL documentation page for each error.
2. Log every 5xx with its request ID using the structured logger from module 03.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-errors-middleware
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RFC 9457 Problem Details (Jul 2023)
