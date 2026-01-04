import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from text_utils import chunk_text, normalize_whitespace, slugify


@given(st.text())
def test_normalize_is_idempotent(text):
    once = normalize_whitespace(text)
    assert normalize_whitespace(once) == once


@given(st.text(), st.integers(min_value=1, max_value=50))
def test_chunks_respect_size_and_cover_text(text, size):
    chunks = chunk_text(text, size)
    assert all(0 < len(c) <= size for c in chunks)
    assert "".join(chunks) == text


@given(st.text(min_size=1), st.integers(min_value=2, max_value=30), st.data())
def test_overlap_chunks_reconstruct_text(text, size, data):
    overlap = data.draw(st.integers(min_value=0, max_value=size - 1))
    chunks = chunk_text(text, size, overlap)
    rebuilt = chunks[0] + "".join(c[overlap:] for c in chunks[1:])
    assert rebuilt == text
    assert all(len(c) <= size for c in chunks)


@given(st.text())
@example("  Hello,   World!  ")
def test_slugify_idempotent_and_clean(text):
    slug = slugify(text)
    assert slugify(slug) == slug
    assert all(c.isascii() and (c.isalnum() or c == "-") for c in slug)
    assert not slug.startswith("-") and not slug.endswith("-")


def test_chunk_examples():
    assert chunk_text("abcdefg", 3) == ["abc", "def", "g"]
    assert chunk_text("abcdefg", 3, 1) == ["abc", "cde", "efg"]
    assert chunk_text("", 3) == []


def test_chunk_validation():
    with pytest.raises(ValueError):
        chunk_text("abc", 0)
    with pytest.raises(ValueError):
        chunk_text("abc", 3, 3)
