import pytest

from hf_generate import count_parameters, generate, load, logits_for, next_token_distribution


@pytest.fixture(scope="module")
def tokenizer():
    return load()[0]


def test_tokenizer_round_trip(tokenizer):
    text = "Reset my password, please."
    ids = tokenizer(text)["input_ids"]
    assert tokenizer.decode(ids) == text
    assert all(isinstance(i, int) for i in ids)


def test_logits_shape_matches_vocabulary(tokenizer):
    logits = logits_for("Hello there")
    n_tokens = len(tokenizer("Hello there")["input_ids"])
    assert logits.shape == (1, n_tokens, load()[1].config.vocab_size)


def test_greedy_generation_is_deterministic():
    a = generate("The printer is", max_new_tokens=8)
    assert a == generate("The printer is", max_new_tokens=8)
    assert len(a) > 0


def test_next_token_distribution_is_sensible():
    top = next_token_distribution("The capital of France is", k=5)
    tokens = [t for t, _ in top]
    probs = [p for _, p in top]
    assert " Paris" in tokens
    assert probs == sorted(probs, reverse=True) and sum(probs) <= 1.0


def test_parameter_count_is_about_135_million():
    assert 130_000_000 < count_parameters() < 140_000_000
