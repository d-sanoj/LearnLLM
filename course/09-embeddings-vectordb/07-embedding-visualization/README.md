# Visualising embedding space

Module 09 · Embeddings & Vector Databases · lesson 7 of 8

**Goal.** PCA and t-SNE projections of clustered text; clusters checked by silhouette score.

## Looking at 384 dimensions in two

Projections help you *debug* an embedding space: do documents from the same topic cluster? Are there outliers or duplicates? Two classic methods:

- **PCA** (principal component analysis): a linear projection onto the directions of greatest variance. Fast, deterministic, preserves global structure, but can hide non-linear clusters.
- **t-SNE** (van der Maaten and Hinton, 2008): a non-linear method that preserves *local* neighbourhoods. Great for seeing clusters; distances between clusters and cluster sizes are not meaningful. Results depend on `perplexity` and the random seed.

UMAP is a popular non-linear alternative with similar caveats. Never draw conclusions from a picture alone: back it with a number such as the **silhouette score** (−1 to 1; higher means tighter, better separated clusters), computed in the original space.

## Code

`project_2d.py` embeds sentences from three topics, projects them with PCA and t-SNE, computes the silhouette score in the original space and in each projection, and writes `plot.png`. Tests check projection shapes, determinism with a fixed seed, and that the topics separate (positive silhouette).

## Exercises

1. Vary t-SNE perplexity (5, 15, 30) and describe how the picture changes.
2. Add a fourth topic that shares vocabulary with an existing one and watch the clusters merge.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-embedding-visualization
python project_2d.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- PCA (1901), t-SNE (2008)
