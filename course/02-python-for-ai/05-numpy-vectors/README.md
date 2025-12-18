# NumPy vectors for ML

Module 02 · Python for AI Engineering · lesson 5 of 7

**Goal.** Arrays, broadcasting, dot product, norms and cosine similarity from first principles.

## Vectors are the currency of AI

Embeddings, model weights and attention scores are all arrays of numbers. **NumPy** (2006, building on Numeric and Numarray; the 1.0 release was October 2006) provides the n-dimensional array that nearly every Python AI library is built on. NumPy 2.0 (June 2024) cleaned up the API.

Ideas you need:

- **Shape and dtype**: `(1000, 384)` means 1000 vectors of 384 numbers each.
- **Vectorisation**: operate on whole arrays instead of Python loops.
- **Broadcasting**: shapes combine automatically, so `matrix - vector` subtracts the vector from each row.
- **Dot product** and **norm**: the building blocks of similarity.
- **Cosine similarity**: the dot product of unit-length vectors, measuring direction and ignoring length. Search engines for embeddings rank by it.

## Code

`vector_ops.py` implements `normalize` (rows to unit length, safe for zero vectors), `cosine_similarity` for a query against a matrix in one matrix multiplication, and `top_k` using `np.argpartition` so only the best k are fully sorted. The test compares the vectorised result to a plain-Python loop.

## Exercises

1. Time a loop against the vectorised version for 100,000 vectors.
2. Add `euclidean_distances` and show that for unit vectors it ranks like cosine.

## Run it

```bash
cd course/02-python-for-ai
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-numpy-vectors
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- NumPy (2006)
