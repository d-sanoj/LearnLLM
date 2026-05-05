# Reflection and guardrails

Module 11 · Agents & Tool Calling · lesson 7 of 12

**Goal.** Self-critique loop and output guardrails with measurable fix rate.

## Let the system check its own work

**Reflection** adds a critique step: generate, evaluate, revise. Reflexion (Shinn et al., March 2023) showed agents improving across attempts by writing verbal feedback about failures into memory. In applications the most reliable critics are **not** the model itself but **deterministic checks**: tests, schemas, linters, policy rules. Use the model as a critic only when no programmatic check exists, and cap the number of revision rounds.

**Output guardrails** are checks applied before anything leaves the system:

- format (valid JSON matching a schema),
- content policy (no secrets, no personal data, allowed topics),
- grounding (citations valid, lesson 10.12),
- action safety (lesson 4).

A guardrail can **block**, **repair** (ask the model to fix with the error message) or **escalate** to a human. Measure it: the **fix rate** is the share of initially failing outputs that pass after revision, and the **false block rate** tracks harm to good outputs.

## Code

`reflect.py` runs a generate–check–revise loop: checkers return error lists (JSON schema check, banned-pattern check for email addresses and API-key-like strings), and a fake model that fixes the specific errors it is told about. `fix_rate` evaluates the loop over a set of prompts. Tests check that valid output passes untouched, broken outputs get repaired, the round cap holds and the fix rate is computed correctly.

## Exercises

1. Add an LLM-as-judge critic for tone and compare it with the deterministic checks.
2. Log every guardrail decision for audit.

## Run it

```bash
cd course/11-agents
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-reflection-guardrails
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Reflexion (Mar 2023)
