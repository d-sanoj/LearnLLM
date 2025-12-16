import pytest

from typing_protocols import (
    Chunk,
    Embedder,
    HashEmbedder,
    LengthEmbedder,
    batch_apply,
    embed_chunks,
    first,
)


def test_both_implementations_satisfy_protocol_without_inheriting():
    assert isinstance(HashEmbedder(), Embedder)
    assert isinstance(LengthEmbedder(), Embedder)
    assert Embedder not in HashEmbedder.__mro__


def test_hash_embedder_is_deterministic_and_sized():
    e = HashEmbedder(dimensions=5)
    assert e.embed("hello") == e.embed("hello")
    assert len(e.embed("hello")) == 5
    assert e.embed("hello") != e.embed("world")


def test_embed_chunks_by_id():
    chunks: list[Chunk] = [
        {"id": "a", "text": "xx", "source": "web"},
        {"id": "b", "text": "xxxx", "source": "pdf"},
    ]
    assert embed_chunks(LengthEmbedder(), chunks) == {"a": [2.0], "b": [4.0]}


def test_batch_apply():
    assert batch_apply([1, 2, 3, 4, 5], lambda x: x * 2, 2) == [[2, 4], [6, 8], [10]]
    with pytest.raises(ValueError):
        batch_apply([1], str, 0)


def test_first_generic():
    assert first([3, 4], 0) == 3
    assert first([], "none") == "none"
