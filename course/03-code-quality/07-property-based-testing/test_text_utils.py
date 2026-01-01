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
