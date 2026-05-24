# Metrics and scorers

Module 12 · Evaluation & Observability · lesson 3 of 8

**Goal.** Exact match, token F1, embedding similarity and rubric scoring.

## Choosing how to score an output

| Scorer | Good for | Weakness |
|---|---|---|
| **Exact match** (after normalisation) | Labels, short factual answers, IDs | Rejects correct paraphrases |
| **Token F1** (SQuAD, June 2016) | Short extractive answers | Rewards overlap even when meaning flips ("not") |
| **Embedding similarity** | Paraphrase-tolerant comparison | Hard to set thresholds; similar ≠ correct |
| **Rubric scoring** | Open-ended answers with explicit criteria | Needs careful rubric design; usually an LLM judge (next lesson) |
| **Programmatic checks** | JSON validity, length limits, required fields, regexes | Only checks form |

Normalisation matters: lowercase, strip punctuation and articles, collapse whitespace, and normalise numbers ("five" vs "5") where appropriate. Report which normalisation you used, or results are not comparable.

## Code

`scorers.py` implements `normalize`, `exact_match`, `token_f1` (precision and recall over token multisets, as in the SQuAD evaluation script), `embedding_similarity` with a pluggable embedder (bag-of-words in tests) and `rubric_score`, which checks a list of weighted criteria, each a predicate. Tests include classic edge cases: articles, punctuation, negation fooling F1, and partial rubric credit.

## Exercises

1. Add number normalisation ("five" → "5") and measure its effect on exact match.
2. Implement ROUGE-L and compare it with token F1 on a few summaries.

## Run it

```bash
cd course/12-evaluation-observability
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-metrics-scorers
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- F1 and EM (SQuAD, 2016)
