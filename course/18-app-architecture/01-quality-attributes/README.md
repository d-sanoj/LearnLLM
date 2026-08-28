# Architecture drivers and quality attributes

Module 18 · Architecture Design for an App Service · lesson 1 of 6

**Goal.** Quality attribute scenarios, trade-offs and utility trees.

## What the architecture must be good at

Functional requirements say *what* the system does; **quality attributes** say *how well*: performance, availability, security, modifiability, cost, and for AI services also output quality and safety. ISO/IEC 25010 (2011) lists the standard set. Architecture is mostly decided by these, not by features.

Vague goals ("must be fast") are not testable. SEI's **quality attribute scenarios** (used by the Architecture Tradeoff Analysis Method, ATAM, around 2000) make them concrete with six parts:

| Part | Example (triage latency) |
|---|---|
| Source | A support agent |
| Stimulus | Opens a new ticket |
| Artifact | Triage service |
| Environment | Normal load, 50 tickets/min |
| Response | Category, priority and summary shown |
| Response measure | p95 ≤ 8 s |

A **utility tree** organises scenarios under attributes and ranks each by business importance and technical difficulty (High/Medium/Low). The (H, H) scenarios drive the architecture and deserve prototypes first.

**Trade-offs** are unavoidable: a larger model raises quality and cost and latency; caching cuts cost and latency but risks stale answers; strict tenant isolation adds cost. Write down which attribute wins in each conflict.

## Code

`drivers.py` defines a `Scenario` type with validation (every part present, measurable response), builds a utility tree for the AI Support Platform, ranks the architectural drivers and detects known conflicts between attributes. Tests check validation, ranking and conflict detection.

## Exercises

1. Add a cost scenario ("monthly LLM spend per 1,000 tickets ≤ $5") and place it in the tree.
2. Pick one (H, H) scenario and sketch two designs that satisfy it.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-quality-attributes
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ISO/IEC 25010 (2011), ATAM (SEI, 2000)
