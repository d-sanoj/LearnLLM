import math

import numpy as np
import pytest

from softmax_ce import cross_entropy, log_softmax, perplexity, softmax, softmax_with_temperature


def test_softmax_handles_huge_logits():
    p = softmax([1000.0, 1000.0, -1000.0])
    assert np.allclose(p, [0.5, 0.5, 0.0])
    assert np.isfinite(log_softmax([1000.0, -1000.0])).all()


def test_matches_naive_when_safe():
    x = np.array([[1.0, 2.0, 3.0], [0.5, 0.1, -1.0]])
    naive = np.exp(x) / np.exp(x).sum(axis=1, keepdims=True)
    assert np.allclose(softmax(x), naive)
    assert np.allclose(log_softmax(x), np.log(naive))


def test_shift_invariance():
    x = np.array([2.0, -1.0, 0.5])
    assert np.allclose(softmax(x), softmax(x + 123.0))


def test_uniform_loss_is_log_vocab_and_perplexity_is_vocab():
    vocab = 50
    loss = cross_entropy(np.zeros((4, vocab)), [0, 1, 2, 3])
    assert loss == pytest.approx(math.log(vocab))
    assert perplexity(loss) == pytest.approx(vocab)


def test_confident_correct_prediction_has_low_loss():
    assert cross_entropy([[10.0, 0.0, 0.0]], [0]) < 0.001
    assert cross_entropy([[10.0, 0.0, 0.0]], [1]) > 9


def test_temperature():
    x = [2.0, 1.0, 0.0]
    sharp, flat = softmax_with_temperature(x, 0.5), softmax_with_temperature(x, 2.0)
    assert sharp[0] > softmax(x)[0] > flat[0]
    with pytest.raises(ValueError):
        softmax_with_temperature(x, 0)
