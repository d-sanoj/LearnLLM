# Golden datasets and an eval harness

Module 12 · Evaluation & Observability · lesson 2 of 8

**Goal.** JSONL cases, runner, scorers and a results report.

## A harness you can run on every change

An evaluation harness is ordinary code: load cases, run the system, score outputs, aggregate, report. Keeping it small and dependency-free means it runs locally, in CI and in notebooks alike (OpenAI open-sourced its Evals framework in March 2023 in the same spirit).

**Case format (JSONL)**, one case per line:

```json
{"id": "refund-1", "input": "...", "expected": "...", "tags": ["billing"], "scorer": "contains"}
```

- Stable `id`s let you compare runs case by case.
- `tags` let you slice results ("billing got worse, everything else improved").
- Each case names its scorer, because one metric rarely fits all cases.

**Golden set hygiene**: version it with the code, review changes like code, add every production bug as a new case, and keep a held-out portion you do not tune against.

## Code

`harness.py` loads `cases.jsonl`, runs any `system(input) -> output` callable (with exceptions recorded as failures, not crashes), applies named scorers, and produces a `Report` with overall and per-tag pass rates plus a Markdown table. Tests run a fake system with a known bug and check per-case results, tag slices, error capture and the Markdown output.

## Exercises

1. Run cases concurrently with a thread pool and keep the report order stable.
2. Save reports as JSON and add a `diff(old, new)` that lists changed cases.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-golden-datasets-harness
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Evals practice
