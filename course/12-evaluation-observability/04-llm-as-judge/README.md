# LLM-as-a-judge

Module 12 · Evaluation & Observability · lesson 4 of 8

**Goal.** Rubric prompts, position bias checks and agreement with human labels (simulated judge).

## Using a model to grade a model

For open-ended outputs, an **LLM judge** with a rubric scales far better than human review. "Judging LLM-as-a-judge" (Zheng et al., June 2023) found strong judges agree with humans about as often as humans agree with each other, but documented biases you must control:

| Bias | Mitigation |
|---|---|
| **Position bias** (pairwise: preferring the first answer) | Judge both orders; count a win only if consistent, else a tie |
| **Verbosity bias** | Rubrics that reward correctness and concision explicitly |
| **Self-preference** | Use a different model family as the judge where possible |
| **Inconsistency** | Temperature 0, structured output, several samples |

Judge design checklist:

- A rubric with concrete levels (1–5 with descriptions), not "rate the quality".
- **Structured output** (`{"score": int, "reason": str}`) validated with Pydantic.
- Ask for the reason *before* the score.
- **Calibrate**: label 30–100 cases by hand and measure agreement (accuracy, Cohen's kappa) before trusting the judge.

## Code

`judge.py` builds a rubric prompt, parses and validates judge output, runs pairwise comparisons in both orders to cancel position bias, and computes accuracy and Cohen's kappa against human labels. A `SimulatedJudge` with a configurable position bias stands in for the model. Tests show the raw biased judge disagreeing with itself across orders and the debiased procedure fixing it, plus kappa on known label sets.

## Exercises

1. Run the rubric prompt against a real model through your provider abstraction and compute kappa on 30 labelled cases.
2. Add a verbosity-bias probe: same answer padded with filler.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-llm-as-judge
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MT-Bench and LLM-as-a-judge (Jun 2023)
