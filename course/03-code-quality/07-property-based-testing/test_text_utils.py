import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from text_utils import chunk_text, normalize_whitespace, slugify


@given(st.text())
def test_normalize_is_idempotent(text):
    once = normalize_whitespace(text)
    assert normalize_whitespace(once) == once
