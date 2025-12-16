"""Protocols, generics and TypedDict for swappable components."""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Sequence
from typing import Literal, Protocol, TypedDict, runtime_checkable


@runtime_checkable
class Embedder(Protocol):
    dimensions: int

    def embed(self, text: str) -> list[float]: ...


class HashEmbedder:
    """Deterministic pseudo-embedding from a hash; good enough for tests."""

    def __init__(self, dimensions: int = 8) -> None:
        self.dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        digest = hashlib.sha256(text.encode()).digest()
        return [digest[i % len(digest)] / 255 for i in range(self.dimensions)]


class LengthEmbedder:
    dimensions = 1

    def embed(self, text: str) -> list[float]:
        return [float(len(text))]


class Chunk(TypedDict):
    id: str
    text: str
    source: Literal["pdf", "web", "wiki"]


def embed_chunks(embedder: Embedder, chunks: Sequence[Chunk]) -> dict[str, list[float]]:
    return {c["id"]: embedder.embed(c["text"]) for c in chunks}


def batch_apply[T, R](items: Sequence[T], fn: Callable[[T], R], size: int) -> list[list[R]]:
    if size < 1:
        raise ValueError("size must be >= 1")
    return [[fn(x) for x in items[i : i + size]] for i in range(0, len(items), size)]


def first[T](items: Sequence[T], default: T) -> T:
    return items[0] if items else default
