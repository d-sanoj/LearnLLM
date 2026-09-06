# Review, fitness functions and evolution

Module 18 · Architecture Design for an App Service · lesson 6 of 6

**Goal.** Architecture fitness functions as tests, review checklist and tech-debt register.

## Keeping the architecture from rotting

Architectures decay one convenient import at a time. *Building Evolutionary Architectures* (Ford, Parsons and Kua, 2017) proposes **fitness functions**: automated checks that an architectural characteristic still holds, run in CI like tests.

Examples:

- **Dependency rules:** the domain layer never imports the web framework or infrastructure (checked here with **import-linter**).
- **Latency budget:** a performance test fails if p95 regresses past the SLO.
- **Contract compatibility:** the OpenAPI diff contains no breaking change (module 17).
- **Cost guard:** average tokens per triage stays under a threshold in the evaluation set.

`arch_tests/test_layers.py` runs import-linter contracts against `supportapp/`, a small layered package (api → service → domain, with infrastructure behind ports), and also demonstrates that a forbidden import is caught.

**Reviews and debt.** `review_checklist.md` is a lightweight architecture review checklist for design docs and pull requests. Technical debt is managed like any backlog: a **debt register** records each item's cost of delay ("interest"), effort to fix and owner, so the team pays down the most expensive debt first.

## Code

`tech_debt.py` implements a debt register: items with interest per sprint, fix effort and age; ranking by a weighted shortest-job-first style score; and a check that flags items without an owner or older than a limit. Tests cover ranking and hygiene checks. `arch_tests/test_layers.py` holds the fitness functions.

## Exercises

1. Add an independence contract: `supportapp.billing` and `supportapp.tickets` modules must not import each other.
2. Add a fitness function that fails if any module in `supportapp/domain` exceeds 300 lines.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-architecture-evolution
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Building Evolutionary Architectures (2017)
