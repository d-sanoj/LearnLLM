# Layered architecture

Module 04 · Layered Architecture & MVC · lesson 3 of 7

**Goal.** Presentation, service, repository, domain layers and the dependency rule.

## Layers and the dependency rule

A **layered architecture** (the "Layers" pattern in *Pattern-Oriented Software Architecture*, Buschmann et al., 1996) organises code into horizontal layers where each layer only depends on the layer below it. For a service:

```text
api          HTTP/CLI: parse input, call a service, format output
service      use cases and business rules; orchestrates
repository   persistence: load and save domain objects
models       plain domain objects used by all layers
```

**The dependency rule:** imports point *down*. `api` may import `service`, `service` may import `repository` and `models`, but `repository` must never import `service` or `api`. Breaking the rule makes layers impossible to test or replace separately.

## Why it matters

- Change the database without touching business rules.
- Test business rules with a fake repository, no web server.
- New team members know where code belongs.

## Code

`ticketsvc/` contains four small modules: `models.py` (a `Ticket` dataclass), `repository.py` (an in-memory store), `service.py` (`TicketService` with rules such as "only open tickets can be closed") and `api.py` (functions that translate between dictionaries and service calls).

`test_layers.py` includes an **architecture test**: it parses each module with `ast`, collects its imports and fails if a lower layer imports a higher one. Rules enforced by tests do not erode.

## Exercises

1. Make `repository.py` import `service.py` and watch the architecture test fail.
2. Add a `priority` field through every layer and note how many files change.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-layered-architecture
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Layered patterns (POSA, 1996)
