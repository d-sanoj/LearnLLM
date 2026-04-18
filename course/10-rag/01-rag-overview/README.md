# RAG: what and why

Module 10 · Retrieval-Augmented Generation · lesson 1 of 17

**Goal.** End-to-end naive RAG with fake LLM and a tiny policy corpus.

## Why retrieval-augmented generation?

A language model only knows what was in its training data, up to its cutoff, and it cannot cite where an answer came from. **Retrieval-augmented generation** (RAG; Lewis et al., 2020) fixes this at query time:

1. **Index**: split your documents into chunks, embed them, store them.
2. **Retrieve**: embed the question and fetch the most similar chunks.
3. **Augment**: put those chunks into the prompt as context.
4. **Generate**: ask the model to answer *only* from the context and to cite sources.

RAG beats fine-tuning when knowledge changes often, must be attributable, or is access-controlled per user. It is not free: every stage (parsing, chunking, retrieval, prompting) can fail, and the rest of this module takes each stage apart and measures it.

## Code

`naive_rag.py` is the whole loop in about 80 lines over two Markdown policy documents in `policy_docs/`: paragraph chunking, a hashing embedder, cosine top-k, a prompt with numbered sources and a fake LLM that answers from the best-matching source sentence (or says it does not know). Tests check that answers cite the right document and that out-of-scope questions are refused.

## Exercises

1. Replace the hashing embedder with the sentence-transformers embedder from module 09.
2. Ask a question whose answer spans both documents. What goes wrong?

## Run it

```bash
cd course/10-rag
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-rag-overview
python naive_rag.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- RAG paper (Lewis et al., May 2020)
