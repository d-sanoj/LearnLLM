# RAG evaluation II: generation

Module 10 · Retrieval-Augmented Generation · lesson 15 of 17

**Goal.** Faithfulness and answer-relevance checks, LLM-as-judge with a fake judge.

## Did the answer use the evidence?

Good retrieval is necessary, not sufficient. Generation can still fail by **hallucinating** beyond the context, ignoring the question, or citing the wrong source. Two core metrics (popularised by RAGAS, September 2023):

- **Faithfulness**: the share of claims in the answer that are supported by the retrieved context. Method: split the answer into atomic claims, then check each claim against the context.
- **Answer relevance**: does the answer address the question?

Checking claims is usually done with an **LLM-as-judge**: a second model with a strict rubric that returns structured verdicts. Judges have biases (verbosity, position, self-preference), so:

- use a fixed rubric and structured output,
- validate the judge against a few dozen human labels before trusting it,
- keep cheap deterministic checks (citation validity, refusal when context is empty, length) alongside.

## Code

`faithfulness.py` splits answers into sentence claims, scores support with a deterministic `OverlapJudge` (content-word coverage; a real LLM judge implements the same `Judge` protocol), computes faithfulness and answer relevance, and validates a judge against human labels with simple agreement. Tests include a hallucinated claim, an off-topic answer and judge agreement, where the overlap judge is fooled by a false claim that reuses the context's words ("five days of annual leave"), which is exactly why judges must be validated.

## Exercises

1. Write the rubric prompt for an LLM judge returning `{"supported": bool, "reason": str}` per claim.
2. Add a "context precision" metric: what share of retrieved chunks the answer actually used.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 15-rag-eval-generation
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LLM-as-a-judge (Jun 2023), RAGAS (Sep 2023)
