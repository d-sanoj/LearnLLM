"""A bigram language model with add-k smoothing, perplexity and sampling."""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from pathlib import Path

BOS, EOS = "<s>", "</s>"


class BigramLM:
    def __init__(self, k: float = 0.1) -> None:
        self.k = k
        self.counts: dict[str, Counter[str]] = defaultdict(Counter)
        self.vocab: set[str] = {EOS}

    def fit(self, sentences: list[str]) -> BigramLM:
        for sentence in sentences:
            tokens = [BOS, *sentence.split(), EOS]
            self.vocab.update(tokens[1:])
            for prev, nxt in zip(tokens, tokens[1:], strict=False):
                self.counts[prev][nxt] += 1
        return self

    def prob(self, prev: str, nxt: str) -> float:
        row = self.counts.get(prev, Counter())
        return (row[nxt] + self.k) / (sum(row.values()) + self.k * len(self.vocab))

    def sentence_logprob(self, sentence: str) -> tuple[float, int]:
        tokens = [BOS, *sentence.split(), EOS]
        total = sum(math.log(self.prob(p, n)) for p, n in zip(tokens, tokens[1:], strict=False))
        return total, len(tokens) - 1

    def perplexity(self, sentences: list[str]) -> float:
        logp, n = 0.0, 0
        for s in sentences:
            lp, count = self.sentence_logprob(s)
            logp, n = logp + lp, n + count
        return math.exp(-logp / n)

    def generate(self, seed: int = 0, max_tokens: int = 20) -> str:
        rng = random.Random(seed)
        words, prev = [], BOS
        vocab = sorted(self.vocab)
        for _ in range(max_tokens):
            nxt = rng.choices(vocab, weights=[self.prob(prev, w) for w in vocab])[0]
            if nxt == EOS:
                break
            words.append(nxt)
            prev = nxt
        return " ".join(words)


def load_corpus(path: Path | None = None) -> list[str]:
    path = path or Path(__file__).with_name("corpus.txt")
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


if __name__ == "__main__":
    model = BigramLM().fit(load_corpus())
    for seed in range(3):
        print(model.generate(seed))
