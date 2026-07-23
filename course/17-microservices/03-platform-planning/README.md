# Planning the platform

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 3 of 18

**Goal.** Service catalog, ownership, SLOs and a validator; milestone plan.

## A plan you can check

Before writing services, write down what exists, who owns it and what "working" means. A **service catalog** (the idea behind tools like Backstage) records, per service: owner team, purpose, dependencies, data stores, the API contract and **service level objectives** (SLOs).

`service_catalog.yaml` describes the AI Support Platform:

- **gateway:** edge routing, auth pass-through and aggregation. SLO 99.9 % availability, p95 < 300 ms excluding downstream LLM time.
- **tickets:** owns the tickets database. SLO 99.9 %, p95 < 150 ms.
- **triage:** LLM classification and summaries. SLO 99.5 %, p95 < 8 s, plus a quality SLO (agreement with human labels ≥ 85 % on the weekly sample).
- **redis:** shared infrastructure for streams, owned by the platform team.

**SLO arithmetic.** 99.9 % monthly availability allows about 43 minutes of downtime per 30 days; 99.5 % allows 3.6 hours. Error budgets turn that into a decision rule: when the budget is spent, reliability work wins over features.

**Milestones** for the rest of the module: contracts first (lesson 4), services (5–7), communication patterns (8–12), tests (13–15), packaging and CI (16–18).

## Code

`validate_catalog.py` loads the YAML and checks: required fields, owners from a known team list, dependencies refer to catalogued services, no dependency cycles, SLO targets in range, latency objectives present, and contract files declared for every HTTP service. It also computes the monthly error budget in minutes. Tests run it on the real catalog and on broken variants.

## Exercises

1. Add a `knowledge` service to the catalog and make the validator pass.
2. Add a rule: a service may not have a higher availability SLO than the services it depends on synchronously.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-platform-planning
python validate_catalog.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Service catalog practice
