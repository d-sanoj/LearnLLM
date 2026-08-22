# Testing II: contract tests

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 14 of 18

**Goal.** Consumer-driven contracts and OpenAPI schema checks between services.

## Catching breaking changes between services

End-to-end tests catch integration bugs late and slowly. **Contract tests** catch them early and locally:

- **Consumer-driven contracts** (the idea behind Pact, 2013): the consumer (gateway) writes down the requests it makes and the parts of the responses it relies on. The provider (tickets) runs that file against itself in its own CI. If the provider removes a field the consumer reads, the provider's build fails before deploy.
- **Schema checks:** the provider's generated OpenAPI document must stay compatible with the agreed contract (`contracts/tickets.yaml` from lesson 4, OpenAPI 3.1). Property-based tools such as **Schemathesis** generate many requests from the schema and check every response conforms and nothing returns a 5xx.

**Matching by type, not value.** A consumer contract should say "`id` is an integer", not "`id` is 1", or it breaks on harmless data differences.

## Code

`consumer_contract.json` lists the gateway's interactions with tickets (create, get, patch with triage fields, 404). `provider_check.py` replays each interaction against the tickets app, applying provider states (setup steps) and type-based matching, and compares the provider's OpenAPI operations with the lesson 4 contract. `test_contracts.py` runs both checks plus a Schemathesis run with a small example budget; it also shows that removing a field from the provider makes the contract check fail.

## Exercises

1. Write a consumer contract for gateway → triage and verify it against the triage app.
2. Add a check that no required request property was added to the provider (a breaking change for old consumers).

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 14-testing-contracts
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Pact (2013), OpenAPI 3.1 (2021)
