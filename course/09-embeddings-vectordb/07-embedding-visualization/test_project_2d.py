import numpy as np

from project_2d import embed, make_corpus, project, silhouettes


def test_projection_shapes_and_determinism() -> None:
    texts, _ = make_corpus(per_topic=10)
    x = embed(texts)
    for method in ("pca", "tsne"):
        a = project(x, method, seed=1)
        assert a.shape == (30, 2)
        np.testing.assert_allclose(a, project(x, method, seed=1))


def test_topics_separate() -> None:
    texts, labels = make_corpus(per_topic=15)
    scores = silhouettes(embed(texts), labels)
    assert scores["original"] > 0
    assert scores["tsne"] > 0.3
