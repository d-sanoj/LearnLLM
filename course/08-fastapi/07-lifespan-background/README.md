# Lifespan, background tasks, concurrency

Module 08 · Building APIs with FastAPI · lesson 7 of 12

**Goal.** Startup and shutdown resources, background tasks, async vs sync routes.

## Resources that live as long as the app

Some objects should be created **once per process**, not per request: HTTP client pools, database engines, loaded ML models, caches. FastAPI's **lifespan** handler (introduced in FastAPI 0.93, March 2023, replacing the older `on_event("startup")` hooks) is an async context manager: code before `yield` runs at startup, code after it at shutdown. Objects are stored on `app.state` and read by dependencies.

## Background tasks

`BackgroundTasks` runs a function **after** the response has been sent: send a notification, write an audit record. It runs in the same process, so it is lost if the process dies; use a real queue (module 19) for anything that must not be lost.

## async def or def?

- `async def` handlers run on the event loop: use them when you `await` I/O (httpx, async DB drivers). Never call blocking code inside them.
- Plain `def` handlers run in a thread pool: fine for blocking libraries.
- CPU-heavy work (model inference) blocks either way; move it to a worker process or a dedicated serving system (module 21).

## Code

`app/lifespan.py` creates an app whose lifespan loads a "model" (a stand-in object with a load counter) and an `httpx.AsyncClient`, closes them at shutdown, exposes them through dependencies, and schedules an audit-log background task after each classification. Tests use `TestClient` as a context manager (which runs the lifespan) and check single loading, cleanup and the background task.

## Exercises

1. Add a readiness endpoint that returns 503 until the model has loaded.
2. Make the model path come from settings.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-lifespan-background
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- FastAPI lifespan (0.93, Mar 2023)
