# Sentence embeddings in practice

Module 09 · Embeddings & Vector Databases · lesson 1 of 8

**Goal.** Encode text with a small sentence-transformers model on CPU and measure similarity.

## From words to sentences

Module 05 built word vectors; retrieval needs one vector per **sentence or passage**. A sentence-embedding model (a transformer encoder fine-tuned with a contrastive objective, as in Sentence-BERT) maps text to a fixed-size vector so that texts with similar meaning land close together.

Key ideas:

- **Pooling**: the encoder yields one vector per token; mean pooling over the attention mask turns them into a single vector.
- **Normalisation**: with L2-normalised vectors, cosine similarity equals the dot product, which makes search cheap.
- **Asymmetric tasks**: some models expect prefixes such as `query:` and `passage:`; always read the model card.
- **Max sequence length**: text beyond the model's limit (256 word pieces for `all-MiniLM-L6-v2`) is silently truncated, so chunk long documents (module 10).

## Code

`embed.py` defines an `Embedder` protocol with two implementations:

- `HashingEmbedder`: a deterministic bag-of-words hashing embedder. It has no notion of meaning, but it is fast and offline, which makes it the right tool for unit tests of everything *around* the model.
- `SentenceTransformerEmbedder`: wraps `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions) on CPU, loaded lazily.

`most_similar` ranks a corpus against a query. The real-model test runs only when the model is already in your Hugging Face cache (run `python embed.py` once to download it).

## Exercises

1. Compare `all-MiniLM-L6-v2` with a larger model on the same sentence pairs.
2. Embed a sentence longer than 256 tokens and show where truncation changes the vector.

## Run it

```bash
cd course/09-embeddings-vectordb
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-sentence-embeddings
python embed.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Sentence-BERT (Aug 2019), all-MiniLM-L6-v2 on HF Hub (2022)
- Care: Models download from Hugging Face; tests use a cached or fake embedder.
