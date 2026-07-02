"""Fit an autoregressive model, a Gaussian mixture and a tiny GAN to 2-D data."""

from __future__ import annotations

import numpy as np
import torch
from numpy.typing import NDArray
from sklearn.datasets import make_moons
from sklearn.mixture import GaussianMixture
from torch import nn

F = NDArray[np.float64]


def data(n: int, seed: int) -> F:
    x, _ = make_moons(n, noise=0.05, random_state=seed)
    return np.asarray(x, dtype=np.float64)


def energy_distance(a: F, b: F) -> float:
    def mean_dist(x: F, y: F) -> float:
        return float(np.linalg.norm(x[:, None] - y[None], axis=-1).mean())

    return 2 * mean_dist(a, b) - mean_dist(a, a) - mean_dist(b, b)


class Autoregressive:
    """p(x1) * p(x2 | x1) over a grid of bins, sampled bin by bin."""

    def __init__(self, bins: int = 30) -> None:
        self.bins = bins

    def fit(self, x: F) -> Autoregressive:
        self.lo, self.hi = x.min(0) - 0.1, x.max(0) + 0.1
        idx = self._bin(x)
        joint = np.ones((self.bins, self.bins)) * 1e-3
        np.add.at(joint, (idx[:, 0], idx[:, 1]), 1)
        self.p1 = joint.sum(1) / joint.sum()
        self.p2_given_1 = joint / joint.sum(1, keepdims=True)
        return self

    def _bin(self, x: F) -> NDArray[np.int64]:
        return np.clip(
            ((x - self.lo) / (self.hi - self.lo) * self.bins).astype(np.int64), 0, self.bins - 1
        )

    def sample(self, n: int, seed: int = 0) -> F:
        rng = np.random.default_rng(seed)
        b1 = rng.choice(self.bins, size=n, p=self.p1)
        b2 = np.array([rng.choice(self.bins, p=self.p2_given_1[b]) for b in b1])
        width = (self.hi - self.lo) / self.bins
        return self.lo + (np.stack([b1, b2], 1) + rng.random((n, 2))) * width


def mixture(x: F, n: int, seed: int = 0) -> F:
    gm = GaussianMixture(n_components=12, random_state=seed).fit(x)
    samples, _ = gm.sample(n)
    return np.asarray(samples)


def gan(x: F, n: int, steps: int = 1500, seed: int = 0) -> F:
    torch.manual_seed(seed)
    gen = nn.Sequential(nn.Linear(4, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 2))
    disc = nn.Sequential(
        nn.Linear(2, 64), nn.LeakyReLU(0.2), nn.Linear(64, 64), nn.LeakyReLU(0.2), nn.Linear(64, 1)
    )
    og = torch.optim.Adam(gen.parameters(), lr=1e-3, betas=(0.5, 0.999))
    od = torch.optim.Adam(disc.parameters(), lr=1e-3, betas=(0.5, 0.999))
    real_all = torch.tensor(x, dtype=torch.float32)
    bce = nn.BCEWithLogitsLoss()
    for _ in range(steps):
        real = real_all[torch.randint(0, len(real_all), (128,))]
        fake = gen(torch.randn(128, 4))
        d_loss = bce(disc(real), torch.ones(128, 1)) + bce(disc(fake.detach()), torch.zeros(128, 1))
        od.zero_grad()
        d_loss.backward()
        od.step()
        g_loss = bce(disc(fake), torch.ones(128, 1))
        og.zero_grad()
        g_loss.backward()
        og.step()
    with torch.no_grad():
        return gen(torch.randn(n, 4)).double().numpy()


def scores(n: int = 400) -> dict[str, float]:
    train, test = data(2000, 0), data(n, 1)
    rng = np.random.default_rng(0)
    noise = rng.uniform(train.min(0), train.max(0), size=(n, 2))
    return {
        "noise": energy_distance(noise, test),
        "autoregressive": energy_distance(Autoregressive().fit(train).sample(n), test),
        "mixture": energy_distance(mixture(train, n), test),
        "gan": energy_distance(gan(train, n), test),
    }


if __name__ == "__main__":
    for k, v in scores().items():
        print(f"{k:15} {v:.4f}")
