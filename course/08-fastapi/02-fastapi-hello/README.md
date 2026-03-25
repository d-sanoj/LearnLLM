# First FastAPI service

Module 08 · Building APIs with FastAPI · lesson 2 of 12

**Goal.** Routes, path and query parameters, automatic OpenAPI docs, running with uvicorn.

## A typed web framework

**FastAPI** (Sebastián Ramírez, first release December 2018) builds on **Starlette** (ASGI web toolkit) and **Pydantic**. Its central idea: declare parameters with Python type hints, and the framework parses, validates, documents and serialises for you.

- Path operations: `@app.get("/tickets/{ticket_id}")`.
- **Path parameters** come from the URL; **query parameters** are any other function arguments with simple types (`?status=open&limit=10`).
- Invalid input returns **422** with a precise error body, before your code runs.
- Every app serves an **OpenAPI** document at `/openapi.json` (OpenAPI 3.0 was released in July 2017; FastAPI now emits 3.1) and interactive docs at `/docs`.
- Run with an ASGI server: `uvicorn app.main:app --reload`.

## Code

`app/main.py` creates the app with a health check, a ticket listing with query parameters (status filter, limit with bounds) and a ticket lookup by ID that returns 404 with `HTTPException`. `test_main.py` uses `fastapi.testclient.TestClient` (requests go through the ASGI app in-process, no server needed) and checks the generated OpenAPI document.

Run it yourself:

```bash
uvicorn app.main:app --reload    # then open http://127.0.0.1:8000/docs
```

## Exercises

1. Add `GET /tickets/count` and notice why route order matters with `/tickets/{ticket_id}`.
2. Add a `tags=["tickets"]` argument and view the grouped docs.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-fastapi-hello
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- FastAPI (Dec 2018), OpenAPI 3.0 (Jul 2017)
