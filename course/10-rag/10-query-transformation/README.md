# Query rewriting and HyDE

Module 10 · Retrieval-Augmented Generation · lesson 10 of 17

**Goal.** Multi-query expansion and HyDE with a fake generator, measured by recall@k.

## Fixing the query instead of the index

User questions are short, vague or phrased differently from your documents. Two LLM-powered transformations help:

- **Multi-query expansion**: ask the model for several rewrites of the question, retrieve for each, and fuse the results (RRF from lesson 9). It improves recall when wording varies.
- **HyDE** (Hypothetical Document Embeddings; Gao et al., December 2022): ask the model to *write a plausible answer passage*, embed that, and search with it. A fake answer looks more like a real document than a question does. The generated passage may be wrong; it is only a search key and is never shown to the user.

Both add an LLM call (latency and cost) before retrieval, so measure the recall gain on a golden set before adopting them. Other rewrites include spelling correction, acronym expansion and "step-back" questions.

## Code

`query_transform.py` defines a `Generator` protocol with a deterministic fake that rewrites queries using a small synonym table and writes HyDE passages from templates. `retrieve_multi` and `retrieve_hyde` wrap a lexical retriever. Tests show recall@2 on a golden set improving from the plain query to multi-query and HyDE.

## Exercises

1. Plug in a real model through the provider abstraction from module 07 and compare.
2. Cache rewrites by normalised query to remove repeat cost.

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 10-query-transformation
python query_transform.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- HyDE (Dec 2022)
