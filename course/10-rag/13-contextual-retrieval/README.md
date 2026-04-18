# Contextual retrieval

Module 10 · Retrieval-Augmented Generation · lesson 13 of 17

**Goal.** Prepend chunk context before indexing (fake LLM) and measure retrieval change.

## Chunks lose their context

A chunk such as *"Revenue grew 3 % over the previous quarter."* is useless on its own: which company, which quarter? Once split from its document, it can no longer match a question like "How did ACME's revenue change in Q2 2023?".

**Contextual retrieval** (published by Anthropic on 19 September 2024) fixes this at ingestion time: for every chunk, an LLM is given the whole document and the chunk and asked for one or two sentences situating the chunk. That context is **prepended** to the chunk before both embedding and BM25 indexing. Anthropic reported large reductions in retrieval failures, especially when combined with BM25 and reranking.

Costs and cautions:

- One LLM call per chunk at ingestion; prompt caching of the shared document makes this affordable.
- Store the original chunk text for display; the context is for retrieval only.
- Re-generate contexts when the document changes (the ingestion manifest from lesson 6 handles that).

## Code

`contextual.py` holds two "quarterly report" documents whose chunks are nearly identical (plus an unrelated outlook document), a fake context generator that extracts the document title and section heading (standing in for the LLM), and a BM25 retriever. Tests show recall@1 rising when chunks are contextualised and check that displayed text is the original chunk.

## Exercises

1. Write the real prompt for the context generator and run it through your provider abstraction.
2. Combine with the hybrid retriever from lesson 9 and measure again.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 13-contextual-retrieval
python contextual.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Anthropic Contextual Retrieval (Sep 19 2024)
- Care: Sep 19 2024 technique (verified): cite source and date.
