import numpy as np
import pytest

from word_vectors import WordVectors, build_vocab, cooccurrence, ppmi

CORPUS = [
    "the cat chased the dog",
    "the dog chased the cat",
    "a cat and a dog played",
    "the dog sleeps near the cat",
    "the invoice shows a refund",
    "a refund for the invoice",
    "the invoice and the refund are late",
    "send the refund with the invoice",
]


@pytest.fixture(scope="module")
def wv():
    return WordVectors(CORPUS, dims=4, window=2)


def test_cooccurrence_is_symmetric():
    tokens = [s.split() for s in CORPUS]
    vocab = build_vocab(tokens)
    m = cooccurrence(tokens, vocab)
    assert np.allclose(m, m.T)
    assert m[vocab["cat"], vocab["chased"]] > 0


def test_ppmi_is_non_negative():
    m = np.array([[0.0, 4.0], [4.0, 1.0]])
    assert (ppmi(m) >= 0).all()


def test_topic_words_cluster(wv):
    assert wv.similarity("cat", "dog") > wv.similarity("cat", "invoice")
    assert wv.similarity("invoice", "refund") > wv.similarity("invoice", "dog")


def test_most_similar_excludes_query(wv):
    neighbours = wv.most_similar("cat", k=3)
    assert "cat" not in neighbours and len(neighbours) == 3
