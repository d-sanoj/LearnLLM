# Testing microservices I: unit and component

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 13 of 18

**Goal.** Test pyramid applied; in-process component tests with ASGI transport.

## The test pyramid, applied

Mike Cohn's **test pyramid** (popularised 2009) says: many fast unit tests, fewer component/service tests, very few end-to-end tests. For microservices the layers are:

| Layer | Scope | Speed | Here |
|---|---|---|---|
| Unit | One function or class, no I/O | Microseconds | `classify`, `can_transition`, `resolve` |
| Component | One service in-process, real HTTP layer, fakes for its dependencies | Milliseconds | tickets app over `httpx.ASGITransport` |
| Contract | The agreement between two services | Milliseconds | lesson 14 |
| End-to-end | Several services as real processes | Seconds | lesson 15 |

**Component tests** drive a service through its real HTTP interface without a network: `httpx.AsyncClient(transport=httpx.ASGITransport(app=app))` calls the ASGI app directly. Its dependencies are replaced at the boundary (a fake LLM, an in-memory repository, an `httpx.MockTransport` for downstream HTTP), never by patching internals.

This lesson tests the services written in lessons 5–7. `conftest.py` adds those lesson folders to `sys.path`, so the tests import exactly the code you wrote there.

## Code

`test_unit.py` holds unit tests (parametrised edge cases for triage parsing, ticket transitions and gateway routing). `test_component.py` holds async component tests (AnyIO) for the tickets and triage services, and a gateway-plus-tickets test where the gateway's downstream transport is the real tickets app mounted through `ASGITransport`.

## Exercises

1. Add a component test for the gateway's 504 mapping using a transport that sleeps.
2. Measure the run time of each layer and check the pyramid shape holds.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 13-testing-unit-component
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Test pyramid (2009)
