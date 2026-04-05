"""Sentence embeddings: a real model and a deterministic fake behind one protocol."""

from __future__ import annotations

import hashlib
import re
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
Matrix = NDArray[np.float32]


class Embedder(Protocol):
    dim: int

    def encode(self, texts: list[str]) -> Matrix: ...


def l2_normalize(x: Matrix) -> Matrix:
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    return (x / np.maximum(norms, 1e-12)).astype(np.float32)


class HashingEmbedder:
    """Bag-of-words hashing trick. Deterministic, offline, meaning-free: ideal for tests."""

    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    def _bucket(self, token: str) -> tuple[int, float]:
        digest = hashlib.blake2b(token.encode(), digest_size=8).digest()
        value = int.from_bytes(digest, "little")
        return value % self.dim, 1.0 if (value >> 32) & 1 else -1.0

    def encode(self, texts: list[str]) -> Matrix:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for row, text in enumerate(texts):
            for token in re.findall(r"[a-z0-9]+", text.lower()):
                idx, sign = self._bucket(token)
                out[row, idx] += sign
        return l2_normalize(out)


class SentenceTransformerEmbedder:
    """Lazily loads a sentence-transformers model on CPU."""

    def __init__(self, model_name: str = MODEL_NAME) -> None:
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name, device="cpu")
        self.dim = int(self.model.get_sentence_embedding_dimension() or 0)

    def encode(self, texts: list[str]) -> Matrix:
        vectors = self.model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        return np.asarray(vectors, dtype=np.float32)


def cosine_matrix(a: Matrix, b: Matrix) -> Matrix:
    return (l2_normalize(a) @ l2_normalize(b).T).astype(np.float32)


def most_similar(
    embedder: Embedder, query: str, corpus: list[str], k: int = 3
) -> list[tuple[str, float]]:
    scores = cosine_matrix(embedder.encode([query]), embedder.encode(corpus))[0]
    order = np.argsort(-scores)[:k]
    return [(corpus[i], float(scores[i])) for i in order]


if __name__ == "__main__":
    corpus = [
        "The cat sat on the mat.",
        "A kitten is resting on a rug.",
        "Stock markets fell sharply today.",
        "Interest rates were raised by the central bank.",
    ]
    model = SentenceTransformerEmbedder()
    for text, score in most_similar(model, "A small cat is lying on a carpet", corpus):
        print(f"{score:.3f}  {text}")
