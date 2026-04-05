import numpy as np
import pytest

from embed import MODEL_NAME, HashingEmbedder, cosine_matrix, most_similar


def model_cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(MODEL_NAME, "config.json"), str)


def test_hashing_embedder_is_deterministic_and_normalised() -> None:
    emb = HashingEmbedder(dim=64)
    a = emb.encode(["hello world", "hello world"])
    assert a.shape == (2, 64)
    np.testing.assert_allclose(a[0], a[1])
    np.testing.assert_allclose(np.linalg.norm(a, axis=1), 1.0, rtol=1e-5)


def test_word_overlap_drives_hashing_similarity() -> None:
    emb = HashingEmbedder()
    sims = cosine_matrix(emb.encode(["red apple pie"]), emb.encode(["apple pie", "blue car"]))
    assert sims[0, 0] > sims[0, 1]


def test_most_similar_returns_k_sorted() -> None:
    corpus = ["alpha beta", "beta gamma", "delta"]
    hits = most_similar(HashingEmbedder(), "beta", corpus, k=2)
    assert len(hits) == 2
    assert hits[0][1] >= hits[1][1]
    assert "delta" not in [t for t, _ in hits]


@pytest.mark.skipif(not model_cached(), reason="model not in local HF cache")
def test_real_model_captures_meaning_without_word_overlap() -> None:
    from embed import SentenceTransformerEmbedder

    model = SentenceTransformerEmbedder()
    corpus = ["A kitten is resting on a rug.", "Interest rates were raised."]
    hits = most_similar(model, "A small cat is lying on a carpet", corpus, k=2)
    assert hits[0][0] == corpus[0]
    assert model.dim == 384
