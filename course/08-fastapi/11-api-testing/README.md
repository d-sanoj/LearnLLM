# Testing APIs

Module 08 · Building APIs with FastAPI · lesson 11 of 12

**Goal.** httpx ASGI client, dependency overrides, database fixtures, contract snapshot of the OpenAPI schema.

## Testing an API at the right levels

An API needs tests at several levels:

- **Unit tests** for services and helpers, with no HTTP at all (modules 03 and 04).
- **API tests** that send real HTTP requests through the ASGI app in-process. Starlette's `TestClient` (2018) is synchronous; for async tests use `httpx.AsyncClient` with `ASGITransport` (httpx, 2019). No server, no network, millisecond speed.
- **Dependency overrides** to replace the database, the LLM client or the current user.
- **Database fixtures** giving each test a clean database (in-memory SQLite, or a transaction rolled back after each test).
- **Contract snapshot**: store the OpenAPI document in the repository and fail the build if it changes unexpectedly. An accidental breaking change (renamed field, removed endpoint) becomes a failing test and a reviewable diff.

## Code

`app.py` is a small ticket API (SQLite through SQLAlchemy, dependency-injected session and "current user"). `conftest.py` provides an in-memory database engine shared across connections with `StaticPool`, a session override and a client fixture. `test_api_client.py` tests the endpoints and an async call with `httpx.AsyncClient`. `test_overrides.py` swaps the current user to test authorisation, and compares the live OpenAPI document with `openapi_snapshot.json` (regenerate deliberately with `UPDATE_SNAPSHOT=1 pytest`).

## Exercises

1. Rename a response field and watch the snapshot test fail; review the diff.
2. Add a test that runs the same request concurrently with `asyncio.gather`.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 11-api-testing
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- httpx (2019), Starlette TestClient (2018)
