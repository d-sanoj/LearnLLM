# Why LLM evaluation is hard

Module 12 · Evaluation & Observability · lesson 1 of 8

**Goal.** Offline vs online evals, benchmark pitfalls, contamination, and metric taxonomy.

## Why you cannot just "look at a few outputs"

Traditional software has deterministic outputs you can assert on. LLM systems produce open-ended text, vary between runs, and fail in ways that depend on the input distribution. Evaluation must therefore be deliberate.

**Offline vs online**

| | Offline evals | Online evals |
|---|---|---|
| When | Before release, in CI | In production |
| Data | Curated golden sets | Real traffic, feedback, sampled reviews |
| Catches | Regressions you anticipated | Problems you did not anticipate |

**Benchmark pitfalls**

- **Contamination**: public benchmark questions leak into training data, inflating scores. Prefer private, task-specific sets.
- **Saturation and mismatch**: a model topping a leaderboard may still fail *your* task, format or language.
- **Metric gaming**: optimising one number (length, keyword overlap) degrades what users care about.
- **Non-determinism**: sampling and provider-side changes mean a single run is an anecdote; repeat and report variance.

**Metric taxonomy** (HELM, November 2022, argued for multi-metric evaluation): reference-based (exact match, F1, similarity to a gold answer), reference-free (format validity, toxicity, faithfulness to context), human or model judgements against a rubric, and operational metrics (latency, cost, error rate). Pick metrics per *failure mode* you care about.

## Code

`taxonomy.py` encodes the taxonomy as data and a `recommend_metrics(task)` helper that maps a task description (has reference answers? needs a format? uses retrieval?) to suggested metrics, plus `run_variance` to show that repeated runs of a stochastic system vary. Tests check recommendations and that variance is reported.

## Exercises

1. List the three most costly failure modes of an assistant you know and map each to a metric.
2. Estimate how many golden cases you need to detect a 5-point accuracy drop.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-why-eval-hard
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- BLEU (2002), ROUGE (2004), MMLU (Sep 2020), HELM (Nov 2022)
