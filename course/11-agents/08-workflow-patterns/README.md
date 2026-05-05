# Workflow patterns

Module 11 · Agents & Tool Calling · lesson 8 of 12

**Goal.** Routing, parallelisation, orchestrator-workers and evaluator-optimiser.

## Five patterns before reaching for an agent

"Building effective agents" (Anthropic, December 2024) catalogues composable workflows that solve most problems without a fully autonomous loop:

| Pattern | Shape | Use when |
|---|---|---|
| **Prompt chaining** | Step A's output feeds step B, with checks between | Tasks decompose into fixed stages |
| **Routing** | Classify, then send to a specialised handler | Distinct input categories need different handling |
| **Parallelisation** | Run sub-tasks concurrently (sectioning) or the same task several times (voting) | Independent sub-tasks, or confidence via agreement |
| **Orchestrator–workers** | A coordinator splits work dynamically and merges results | Sub-tasks are not known in advance |
| **Evaluator–optimiser** | One call generates, another evaluates and feeds back, in a loop | Clear evaluation criteria exist |

Each is a few dozen lines of ordinary code around LLM calls, which makes them easy to test, trace and reason about.

## Code

`patterns.py` implements all five with fake LLM functions: `chain` with a gate, `route`, `parallel_sections` and `vote` using `asyncio.gather`, `orchestrate`, and `evaluate_optimise`. Tests check behaviour, that parallel calls really run concurrently (total time close to one call, not the sum), and that voting picks the majority.

## Exercises

1. Add a timeout per parallel branch and return partial results.
2. Combine routing and orchestrator-workers for a "research question" router.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-workflow-patterns
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Building effective agents (Dec 19 2024)
- Care: Dec 2024 source (verified).
