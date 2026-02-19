"""A two-layer MLP with manual backpropagation, in NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]
X_XOR = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=np.float64)
Y_XOR = np.array([[0], [1], [1], [0]], dtype=np.float64)


def sigmoid(z: Array) -> Array:
    return 1 / (1 + np.exp(-z))


class MLP:
    def __init__(self, n_in: int = 2, n_hidden: int = 4, seed: int = 1) -> None:
        rng = np.random.default_rng(seed)
        self.params: dict[str, Array] = {
            "W1": rng.normal(0, 1, (n_in, n_hidden)),
            "b1": np.zeros(n_hidden),
            "W2": rng.normal(0, 1, (n_hidden, 1)),
            "b2": np.zeros(1),
        }

    def forward(self, x: Array) -> tuple[Array, dict[str, Array]]:
        p = self.params
        h = np.tanh(x @ p["W1"] + p["b1"])
        out = sigmoid(h @ p["W2"] + p["b2"])
        return out, {"x": x, "h": h, "out": out}

    @staticmethod
    def loss(out: Array, y: Array) -> float:
        eps = 1e-12
        return float(-np.mean(y * np.log(out + eps) + (1 - y) * np.log(1 - out + eps)))

    def backward(self, cache: dict[str, Array], y: Array) -> dict[str, Array]:
        n = y.shape[0]
        d_logits = (cache["out"] - y) / n  # sigmoid + BCE simplifies to this
        d_h = d_logits @ self.params["W2"].T * (1 - cache["h"] ** 2)
        return {
            "W2": cache["h"].T @ d_logits,
            "b2": d_logits.sum(axis=0),
            "W1": cache["x"].T @ d_h,
            "b1": d_h.sum(axis=0),
        }

    def train(self, x: Array, y: Array, steps: int = 3000, lr: float = 0.5) -> list[float]:
        history = []
        for _ in range(steps):
            out, cache = self.forward(x)
            history.append(self.loss(out, y))
            for name, grad in self.backward(cache, y).items():
                self.params[name] -= lr * grad
        return history


if __name__ == "__main__":
    net = MLP()
    losses = net.train(X_XOR, Y_XOR)
    print(f"loss {losses[0]:.3f} -> {losses[-1]:.4f}", net.forward(X_XOR)[0].round(2).ravel())
