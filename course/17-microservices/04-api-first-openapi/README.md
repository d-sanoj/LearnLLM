# API-first with OpenAPI

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 4 of 18

**Goal.** Write OpenAPI 3.1 contracts first and lint them.

## Contracts before code

**API-first** means the HTTP contract is written, reviewed and agreed before any implementation. Consumers (the gateway, a front end) and providers (tickets, triage) can then work in parallel, and the contract becomes the source for mocks, client generation and contract tests (lesson 14).

**OpenAPI 3.1** (February 2021) aligned its schema dialect with JSON Schema 2020-12, so the same schemas can validate payloads directly. A good contract has:

- `info.version` and a versioning policy (additive changes only within a major version).
- A unique `operationId` per operation (used by code generators).
- Explicit request bodies and response schemas for every status code you return, including errors.
- Reusable `components/schemas` instead of copy-pasted inline objects.
- A consistent error shape (here: `{"detail": string}`, matching FastAPI).

`contracts/tickets.yaml` and `contracts/triage.yaml` are the contracts for the two core services.

## Code

`check_contracts.py` is a small linter: correct `openapi` version, unique operation ids, every operation has a success response and at least one documented error, every `$ref` resolves, and path parameters are declared. Tests lint both contracts and a set of broken fragments.

## Exercises

1. Add `GET /tickets/{id}/history` to the contract and make the linter pass.
2. Add a lint rule that every schema property has a `description`.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-api-first-openapi
python check_contracts.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- OpenAPI 3.1 (Feb 2021)
