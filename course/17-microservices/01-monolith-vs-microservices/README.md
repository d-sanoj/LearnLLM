# Monolith vs microservices

Module 17 · Microservices: Plan, Build, Test, Ship · lesson 1 of 18

**Goal.** Trade-offs and a weighted decision tool; the modular monolith as default.

## Start with the question, not the answer

James Lewis and Martin Fowler's article *Microservices* (March 2014) described services that are independently deployable, organised around business capabilities, own their data and communicate over lightweight protocols. Those properties buy things and cost things:

| Microservices give you | Microservices cost you |
|---|---|
| Independent deploys per team | Network calls that fail, time out and need retries |
| Scaling hot paths separately (e.g. GPU inference) | Distributed data: no cross-service transactions |
| Fault isolation (if done well) | Observability, tracing and on-call across many processes |
| Technology choice per service | Contract versioning, CI/CD and infrastructure per service |

**Default: a modular monolith.** One deployable with strict internal module boundaries (the layered structure from module 04) gets most of the design benefit at a fraction of the operational cost. Extract a service when a concrete driver appears: a team that must ship independently, a component with very different scaling or hardware (an embedding or inference worker), or a hard isolation requirement.

For the AI Support Platform built in this module, we split into gateway, tickets and triage services because the triage path calls slow LLMs and scales differently, and because the point of the module is to practise the patterns. A real team of three would likely start with a modular monolith.

## Code

`decision_matrix.py` scores architecture options against weighted drivers (team count, deploy independence, scaling divergence, operational maturity, latency sensitivity) and explains which drivers decided. Tests check that a small team with low operational maturity gets the modular monolith, and that strong independent-scaling and team-autonomy needs tip towards services.

## Exercises

1. Add a "regulatory isolation" driver and re-run the scenarios.
2. Score your own current project and write down which driver would trigger an extraction.

## Run it

```bash
cd course/17-microservices
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-monolith-vs-microservices
python decision_matrix.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Microservices article (Fowler and Lewis, Mar 2014)
