"""Fixed-window chunking by characters or tokens, with overlap."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    text: str


def _windows(n: int, size: int, overlap: int) -> list[tuple[int, int]]:
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    step = size - overlap
    out = []
    start = 0
    while True:
        end = min(start + size, n)
        out.append((start, end))
        if end >= n:
            return out
        start += step


def chunk_chars(text: str, size: int, overlap: int = 0) -> list[Span]:
    return [Span(s, e, text[s:e]) for s, e in _windows(len(text), size, overlap)]


def chunk_tokens(
    text: str,
    size: int,
    overlap: int,
    encode: Callable[[str], list[int]],
    decode: Callable[[list[int]], str],
) -> list[str]:
    ids = encode(text)
    return [decode(ids[s:e]) for s, e in _windows(len(ids), size, overlap)]


def reassemble(spans: list[Span]) -> str:
    out = ""
    for span in spans:
        out += span.text[len(out) - span.start :]
    return out


class WhitespaceTokenizer:
    """Toy reversible tokenizer: token = word plus its trailing whitespace."""

    def __init__(self) -> None:
        self.vocab: dict[str, int] = {}
        self.inverse: list[str] = []

    def encode(self, text: str) -> list[int]:
        import re

        ids = []
        for piece in re.findall(r"\S+\s*|\s+", text):
            if piece not in self.vocab:
                self.vocab[piece] = len(self.inverse)
                self.inverse.append(piece)
            ids.append(self.vocab[piece])
        return ids

    def decode(self, ids: list[int]) -> str:
        return "".join(self.inverse[i] for i in ids)
