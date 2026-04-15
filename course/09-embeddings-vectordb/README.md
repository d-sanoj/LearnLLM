# 09 · Embeddings & Vector Databases

Semantic vectors and the databases that search them.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-04-04T14:37:06Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Sentence embeddings in practice](01-sentence-embeddings/) | Sentence-BERT (Aug 2019), all-MiniLM-L6-v2 on HF Hub (2022) |
| 02 | [Similarity and nearest neighbours](02-similarity-nearest-neighbors/) | Vector space model (1975) |
| 03 | [Approximate search: HNSW, IVF, PQ](03-ann-hnsw-faiss/) | HNSW (Mar 2016), FAISS (Feb 2017) |
| 04 | [Vector database basics with Chroma](04-chroma-basics/) | Chroma (Feb 2023) |
| 05 | [Qdrant and pgvector compared](05-qdrant-pgvector/) | Qdrant (2021), pgvector (2021) |
| 06 | [Choosing an embedding model](06-embedding-model-selection/) | MTEB (Oct 2022) |
| 07 | [Visualising embedding space](07-embedding-visualization/) | PCA (1901), t-SNE (2008) |
| 08 | [Semantic search service](08-semantic-search-service/) | Combines the lessons above |
