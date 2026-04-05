# Approximate search: HNSW, IVF, PQ

Module 09 · Embeddings & Vector Databases · lesson 3 of 8

**Goal.** Build flat, IVF and HNSW indexes with FAISS; recall vs latency trade-off.

## When exact search gets too slow

Approximate nearest-neighbour (ANN) indexes trade a little **recall** for large speed-ups. FAISS (Facebook AI Similarity Search) implements the main families:

| Index | Idea | Knobs |
|---|---|---|
| `IndexFlatIP` / `IndexFlatL2` | Exact brute force | none |
| `IndexIVFFlat` | k-means partitions the space into `nlist` cells; search only `nprobe` nearest cells | `nlist`, `nprobe` |
| `IndexIVFPQ` | IVF plus **product quantisation**: vectors compressed to `m` sub-codes of `nbits` each | `m`, `nbits` |
| `IndexHNSWFlat` | Hierarchical navigable small-world graph; greedy walk from coarse to fine layers | `M`, `efConstruction`, `efSearch` |

IVF and PQ need a **training** step on representative vectors. HNSW needs no training, gives excellent recall, but uses more memory and supports no cheap deletion.

The only honest way to choose settings is to measure **recall@k against exact search** and latency on your own data.

## Code

`ann_faiss.py` builds each index type from one function, then `benchmark` reports recall@10 and query time against a flat index. Tests check that the flat index is exact, that raising `nprobe` and `efSearch` never lowers recall on a clustered dataset, and that PQ compresses memory.

## Exercises

1. Plot recall against `nprobe` for `nlist` = 64 and 256.
2. Measure index build time for HNSW with `M` = 8, 32 and 64.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-ann-hnsw-faiss
python ann_faiss.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- HNSW (Mar 2016), FAISS (Feb 2017)
