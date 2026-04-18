import random

import pytest

from chunk_fixed import WhitespaceTokenizer, chunk_chars, chunk_tokens, reassemble


def test_simple_windows() -> None:
    spans = chunk_chars("abcdefghij", size=4, overlap=1)
    assert [s.text for s in spans] == ["abcd", "defg", "ghij"]


def test_no_loss_and_size_limits_random() -> None:
    rng = random.Random(0)
    for _ in range(300):
        text = "".join(rng.choice("ab c\n") for _ in range(rng.randint(0, 200)))
        size = rng.randint(1, 40)
        overlap = rng.randint(0, size - 1)
        spans = chunk_chars(text, size, overlap)
        assert reassemble(spans) == text
        assert all(len(s.text) <= size for s in spans)
        for a, b in zip(spans, spans[1:], strict=False):
            assert a.end - b.start == overlap


def test_token_chunks_respect_token_budget() -> None:
    tok = WhitespaceTokenizer()
    text = " ".join(f"w{i}" for i in range(23))
    chunks = chunk_tokens(text, 5, 2, tok.encode, tok.decode)
    assert all(len(tok.encode(c)) <= 5 for c in chunks)
    assert chunks[0].split() == ["w0", "w1", "w2", "w3", "w4"]
    assert chunks[1].split()[0] == "w3"
    assert chunks[-1].split()[-1] == "w22"


@pytest.mark.parametrize(("size", "overlap"), [(0, 0), (5, 5), (5, -1)])
def test_invalid_parameters(size: int, overlap: int) -> None:
    with pytest.raises(ValueError):
        chunk_chars("abc", size, overlap)
