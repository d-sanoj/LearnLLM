# Dependency injection

Module 04 · Layered Architecture & MVC · lesson 5 of 7

**Goal.** Constructor injection, composition root, swapping fakes in tests; no framework needed.

## Pass dependencies in; do not reach out for them

**Dependency injection (DI)** means a class receives the things it needs (repository, clock, ID generator, LLM client) instead of creating them. The term was popularised by Martin Fowler's 2004 article "Inversion of Control Containers and the Dependency Injection pattern".

```python
class TicketService:
    def __init__(self, repo, clock, ids): ...   # constructor injection
```

Benefits: tests substitute fakes (a fixed clock makes timestamps predictable); components can be swapped; dependencies are visible in the signature.

## The composition root

Somewhere the real objects must be created and wired together. Do it in **one place near the program entry point**, the *composition root*, and nowhere else. Business classes never call `Container()` or import concrete adapters.

You do not need a framework. A plain function or a small class that builds the object graph is clear, debuggable and type-checked. Frameworks (for example `dependency-injector`) help only in very large graphs. FastAPI's own `Depends` mechanism is a lightweight form of DI that you will use in the API module.

## Code

`ticketsvc/` here contains a `TicketService` with injected `Clock` and `IdGenerator` protocols, and `container.py`: `build_production()` and `build_for_test()` return a configured service. Tests show a fixed clock and sequential IDs, and that the service module imports no concrete adapters.

## Exercises

1. Add an injected `Notifier` and a fake that records messages.
2. Add `build_from_settings(settings)` that chooses adapters by environment.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-dependency-injection
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Inversion of Control article (Fowler, 2004)
