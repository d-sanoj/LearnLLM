"""Count-based word vectors: co-occurrence, PPMI and SVD."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def build_vocab(sentences: list[list[str]]) -> dict[str, int]:
    words = sorted({w for s in sentences for w in s})
    return {w: i for i, w in enumerate(words)}


def cooccurrence(
    sentences: list[list[str]], vocab: dict[str, int], window: int = 2
) -> NDArray[np.float64]:
    m = np.zeros((len(vocab), len(vocab)))
    for sentence in sentences:
        for i, word in enumerate(sentence):
            lo, hi = max(0, i - window), min(len(sentence), i + window + 1)
            for j in range(lo, hi):
                if j != i:
                    m[vocab[word], vocab[sentence[j]]] += 1
    return m


def ppmi(m: NDArray[np.float64]) -> NDArray[np.float64]:
    total = m.sum()
    row = m.sum(axis=1, keepdims=True)
    col = m.sum(axis=0, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((m * total) / (row * col))
    pmi[~np.isfinite(pmi)] = 0.0
    return np.maximum(pmi, 0.0)


class WordVectors:
    def __init__(self, sentences: list[str], dims: int = 5, window: int = 2) -> None:
        tokens = [s.lower().split() for s in sentences]
        self.vocab = build_vocab(tokens)
        self.words = list(self.vocab)
        u, s, _ = np.linalg.svd(ppmi(cooccurrence(tokens, self.vocab, window)))
        vectors = u[:, :dims] * s[:dims]
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        self.vectors = vectors / np.where(norms == 0, 1, norms)

    def similarity(self, a: str, b: str) -> float:
        return float(self.vectors[self.vocab[a]] @ self.vectors[self.vocab[b]])

    def most_similar(self, word: str, k: int = 3) -> list[str]:
        scores = self.vectors @ self.vectors[self.vocab[word]]
        order = [self.words[i] for i in np.argsort(-scores)]
        return [w for w in order if w != word][:k]
