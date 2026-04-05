"""Project clustered text embeddings to 2-D with PCA and t-SNE."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score

TOPICS: dict[str, list[str]] = {
    "cooking": ["oven", "recipe", "garlic", "simmer", "pasta", "sauce", "bake", "flour"],
    "finance": ["stock", "bond", "interest", "rate", "market", "dividend", "inflation", "bank"],
    "space": ["orbit", "rocket", "planet", "galaxy", "telescope", "launch", "moon", "star"],
}


def make_corpus(per_topic: int = 20, seed: int = 0) -> tuple[list[str], list[int]]:
    rng = np.random.default_rng(seed)
    texts, labels = [], []
    for label, words in enumerate(TOPICS.values()):
        for _ in range(per_topic):
            texts.append("the " + " ".join(rng.choice(words, size=4, replace=False)))
            labels.append(label)
    return texts, labels


def embed(texts: list[str], dim: int = 128) -> NDArray[np.float32]:
    out = np.zeros((len(texts), dim), dtype=np.float32)
    for i, t in enumerate(texts):
        for tok in re.findall(r"[a-z]+", t.lower()):
            h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "little")
            out[i, h % dim] += 1.0
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def project(x: NDArray[np.float32], method: str, seed: int = 0) -> NDArray[np.float64]:
    if method == "pca":
        return np.asarray(PCA(n_components=2, random_state=seed).fit_transform(x))
    perplexity = min(15.0, (len(x) - 1) / 3)
    tsne = TSNE(n_components=2, perplexity=perplexity, random_state=seed, init="pca")
    return np.asarray(tsne.fit_transform(x))


def silhouettes(x: NDArray[np.float32], labels: list[int]) -> dict[str, float]:
    return {
        "original": float(silhouette_score(x, labels, metric="cosine")),
        "pca": float(silhouette_score(project(x, "pca"), labels)),
        "tsne": float(silhouette_score(project(x, "tsne"), labels)),
    }


def save_plot(x: NDArray[np.float32], labels: list[int], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    names = list(TOPICS)
    for ax, method in zip(axes, ("pca", "tsne"), strict=True):
        pts = project(x, method)
        for label, name in enumerate(names):
            sel = np.array(labels) == label
            ax.scatter(pts[sel, 0], pts[sel, 1], s=14, label=name)
        ax.set_title(method.upper())
    axes[0].legend()
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    texts, labels = make_corpus()
    vectors = embed(texts)
    print({k: round(v, 3) for k, v in silhouettes(vectors, labels).items()})
    save_plot(vectors, labels, Path(__file__).with_name("plot.png"))
