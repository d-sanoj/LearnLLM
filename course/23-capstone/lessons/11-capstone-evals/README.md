# Evaluation suite and CI gate

Module 23 · Capstone: AI Support Platform · lesson 11 of 22

**Goal.** Golden-set evaluation with thresholds wired into CI.

## A quality gate, not a vibe check

Module 12 built evaluation harnesses; here one becomes a **CI gate** (NFR-2). `evals/golden.jsonl` lists questions with the expected source, or `null` when the platform should refuse. `evals/run_evals.py` runs each question through the real `QAService` (with the offline embedder and `FakeLLM`, so it is deterministic) and computes:

- **retrieval recall@k:** the expected source is among the retrieved chunks;
- **citation accuracy:** the answer cites the expected source;
- **refusal accuracy:** the platform refuses exactly when it should (both missed refusals and over-refusals count as errors);
- **groundedness proxy:** share of answers whose words mostly appear in the cited sources.

Thresholds live next to the data. The script prints a JSON report and **exits non-zero** if any metric falls below its threshold, so CI (lesson 18) fails the build. Every bug report about a wrong answer should become a new golden item, so the set grows with the product.

## Exercises

1. Add five golden items from the error-code article and one tricky refusal ("Can I get a refund in bitcoin?").
2. Run the evaluation with the real embedder and a hosted model, and compare against the offline numbers.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Evals (this course)
