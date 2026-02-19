import math

import pytest

from bigram_lm import BOS, BigramLM, load_corpus


@pytest.fixture(scope="module")
def model():
    return BigramLM(k=0.1).fit(load_corpus())


def test_probabilities_sum_to_one(model):
    for prev in (BOS, "the", "printer", "never-seen"):
        assert sum(model.prob(prev, w) for w in model.vocab) == pytest.approx(1.0)


def test_seen_pairs_are_more_likely_than_unseen(model):
    assert model.prob("the", "printer") > model.prob("the", "password")


def test_real_sentence_beats_shuffled(model):
    real = model.perplexity(["the printer is jammed"])
    shuffled = model.perplexity(["jammed is printer the"])
    assert real < shuffled


def test_uniform_model_has_perplexity_equal_to_vocab_size():
    m = BigramLM(k=1e9).fit(["a b c"])
    assert m.perplexity(["a b c"]) == pytest.approx(len(m.vocab), rel=1e-3)


def test_generation_is_reproducible_and_in_vocab(model):
    text = model.generate(seed=3)
    assert text == model.generate(seed=3)
    assert all(word in model.vocab for word in text.split())


def test_logprob_is_negative(model):
    lp, n = model.sentence_logprob("please reset my password")
    assert lp < 0 and n == 5
    assert math.isfinite(lp)
