# Architecture styles compared

Module 18 · Architecture Design for an App Service · lesson 3 of 6

**Goal.** Layered, modular monolith, event-driven, serverless and microservices scored against drivers.

## Choosing a style on purpose

| Style | Shape | Strong at | Weak at |
|---|---|---|---|
| **Layered** | Presentation → application → domain → infrastructure | Simplicity, familiarity | Changes often cut through every layer |
| **Modular monolith** | One deployable, modules with enforced boundaries | Modifiability with low ops cost | Independent scaling and deploys |
| **Event-driven** | Components react to events through a broker | Decoupling, extensibility, absorbing load spikes | Debuggability, end-to-end consistency |
| **Serverless** | Functions triggered by events, platform-managed scaling | Spiky, low-volume workloads, ops cost | Cold starts, long-running GPU work, vendor lock-in |
| **Microservices** | Independently deployable services per capability | Team autonomy, independent scaling | Operational complexity, distributed data |

Styles combine: the AI Support Platform is microservices at the top level, each service is layered inside, and triage is event-driven.

AI workloads add specific pressures: long and variable latency (streaming, async jobs), GPU-bound components that scale differently from CRUD, and cost per request. These usually push LLM-heavy work into separate, asynchronously fed workers whatever the overall style.

## Code

`styles.py` scores each style against weighted quality-attribute drivers (from lesson 1) with a fit table, returns a ranked list with the reasons and flags **disqualifiers** (for example, serverless for multi-minute GPU jobs). Tests check the recommendations for three scenarios: an internal tool, the AI Support Platform and a spiky webhook processor.

## Exercises

1. Add "space-based" or "pipeline" style to the fit table with justified scores.
2. Change one weight and explain why the ranking changes.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-architecture-styles
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Architecture style literature (2000s)
