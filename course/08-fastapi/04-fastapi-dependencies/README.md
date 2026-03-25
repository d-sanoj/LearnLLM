# Dependency injection in FastAPI

Module 08 · Building APIs with FastAPI · lesson 4 of 12

**Goal.** Depends, Annotated, overrides for tests, settings and services as dependencies.

## Dependencies are injected, so tests can swap them

FastAPI's `Depends` is dependency injection (module 04) built into the framework. A dependency is any callable; FastAPI calls it per request and passes the result to your handler. Dependencies can depend on other dependencies, and `yield` dependencies run cleanup after the response.

Since FastAPI 0.95 (March 2023) the recommended style is `Annotated`:

```python
SettingsDep = Annotated[Settings, Depends(get_settings)]
def handler(settings: SettingsDep): ...
```

Typical dependencies: settings, a database session, the current user, an LLM client, a repository or service object.

## Overrides

`app.dependency_overrides[get_service] = lambda: fake_service` replaces a dependency for tests without touching handler code. This is the main reason to route every external resource through a dependency.

## Code

`app/deps.py` defines `Settings`, a `TicketService` built from a repository dependency, and an API-key check dependency that raises 401. `app/main.py` uses them with `Annotated` aliases. Tests override the repository with a pre-filled fake and the settings with a known key, and verify a `yield` dependency's cleanup ran.

## Exercises

1. Add a `get_request_id` dependency that reads or generates an `X-Request-ID` header.
2. Make the API-key dependency apply to a whole `APIRouter`.

## Run it

```bash
cd course/08-fastapi
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-fastapi-dependencies
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- FastAPI Annotated dependencies (0.95, Mar 2023)
