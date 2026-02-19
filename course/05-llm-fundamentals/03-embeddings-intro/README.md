# Words to vectors

Module 05 · LLM Fundamentals · lesson 3 of 15

**Goal.** Co-occurrence vectors and cosine similarity, the idea behind word2vec.

## Words as points in space

*"You shall know a word by the company it keeps"* (J. R. Firth, 1957). The **distributional hypothesis** says words that appear in similar contexts have similar meanings. Turn each word into a vector describing its contexts and similar words end up close together.

## From counts to dense vectors

1. Build a **co-occurrence matrix**: how often does word j appear within a window of word i?
2. Reweight with **PPMI** (positive pointwise mutual information), which down-weights frequent words such as "the".
3. Compress with **SVD** to a few dense dimensions, keeping the strongest patterns. This is close to Latent Semantic Analysis (1990).

**word2vec** (Mikolov et al., January 2013) learned such vectors with a small neural network trained to predict neighbours, and showed the famous analogies (king − man + woman ≈ queen). Levy and Goldberg (2014) showed skip-gram is implicitly factorising a shifted PMI matrix, so the count method here is the same idea in closed form.

Modern **embedding models** (module 09) apply the idea to whole sentences using transformers.

## Code

`word_vectors.py` builds co-occurrence counts with a sliding window, applies PPMI, reduces with NumPy's SVD and answers `most_similar(word)`. The tests use a tiny corpus with two clear topics (pets and billing) and check that words cluster by topic.

## Exercises

1. Change the window size from 2 to 5 and observe the neighbours.
2. Try an analogy with vector arithmetic on a larger corpus.

## Run it

```bash
cd course/05-llm-fundamentals
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-embeddings-intro
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- word2vec (Jan 2013)
