# Service 2: Ticket service

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 6 of 18

**Goal.** CRUD service owning its data with the layered structure from the architecture module.

## A service that owns its data

**Database per service** (one of the core microservice patterns, described from 2014 on) means only the tickets service reads and writes the tickets tables. Other services get ticket data through its API or its events, never by querying its database. This keeps schema changes local.

The service reuses the **layered structure from module 04**:

- **API layer** (`tickets/app.py`): HTTP, validation and status codes only.
- **Domain** (`Ticket`, `TicketIn`, `TicketPatch` and the status transition rules).
- **Repository** (`tickets/repo.py`): a `TicketRepo` protocol with an in-memory implementation and a SQLite implementation; the app depends on the protocol.

**Status transitions** are a domain rule, not a database constraint: `open → triaged → resolved`, `open → resolved`, and reopening `resolved → open`. Anything else is a `409 Conflict`.

The API follows `contracts/tickets.yaml` from lesson 4; lesson 14 checks that automatically.

## Code

Tests run the API against both repository implementations (parametrised fixture), covering create, list by status, get, patch, invalid transitions and 404s.

## Exercises

1. Add optimistic concurrency with a `version` field and `If-Match`.
2. Publish a `TicketOpened` event after a successful create (you will wire it in lesson 9).

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-ticket-service
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Database per service (2014)
