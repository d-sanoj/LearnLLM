# RAG evaluation I: retrieval

Module 10 · Retrieval-Augmented Generation · lesson 14 of 17

**Goal.** recall@k, MRR and nDCG against a labelled golden set.

## Measure retrieval before tuning anything

Every change in this module (chunk size, hybrid weights, reranking) needs a number to justify it. A **golden set** is a list of realistic questions, each labelled with the chunk or document IDs that contain the answer. Fifty well-chosen questions beat a thousand synthetic ones; include easy lookups, paraphrases, identifier queries and questions with *no* answer.

Metrics (Järvelin and Kekäläinen formalised nDCG in 2002):

| Metric | Question it answers |
|---|---|
| Hit rate / recall@k | Is the evidence anywhere in the top k? (Most important for RAG: the model can only use what it sees) |
| Precision@k | How much of the context is relevant? (Noise costs tokens and can mislead) |
| MRR | How high is the first relevant result? |
| nDCG@k | Graded relevance with position discount |

Run the evaluation in CI (module 12) and fail the build when recall drops.

## Code

`golden_qa.jsonl` holds questions with relevant chunk IDs over a small corpus defined in `metrics.py`. `metrics.py` implements the metrics, an `evaluate(retriever, golden, k)` report and `compare` for two retrievers. Tests check each metric against hand-worked rankings and that a better retriever wins the comparison.

## Exercises

1. Add five questions that have no answer and decide how to score them.
2. Break down recall by question type (lookup, paraphrase, identifier).

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 14-rag-eval-retrieval
python metrics.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- nDCG (2002), MRR (TREC-8, 1999)
