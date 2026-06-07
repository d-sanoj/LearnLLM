"""Mini sweep exposing overfitting and forgetting on a toy two-task problem."""

from __future__ import annotations

import copy
from dataclasses import dataclass

import torch
from torch import nn


def task_data(
    task: str, n: int, seed: int, lo: float = -3.0, hi: float = 3.0
) -> tuple[torch.Tensor, torch.Tensor]:
    """Task A: sin(x). Task B: sin(x) + 0.5x. B is only trained on x > 0, so a model
    that learns B without forgetting keeps A's behaviour on x < 0 (the probe region)."""
    g = torch.Generator().manual_seed(seed)
    x = torch.rand(n, 1, generator=g) * (hi - lo) + lo
    y = torch.sin(x) if task == "A" else torch.sin(x) + 0.5 * x
    return x, y + 0.1 * torch.randn(n, 1, generator=g)


def mlp(seed: int = 0) -> nn.Module:
    torch.manual_seed(seed)
    return nn.Sequential(
        nn.Linear(1, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1)
    )


def fit(model: nn.Module, x: torch.Tensor, y: torch.Tensor, epochs: int, lr: float) -> None:
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    for _ in range(epochs):
        opt.zero_grad()
        nn.functional.mse_loss(model(x), y).backward()
        opt.step()


def mse(model: nn.Module, x: torch.Tensor, y: torch.Tensor) -> float:
    with torch.no_grad():
        return float(nn.functional.mse_loss(model(x), y))


def pretrained_on_a() -> nn.Module:
    model = mlp()
    fit(model, *task_data("A", 512, 1), epochs=1500, lr=0.01)
    return model


@dataclass
class Run:
    lr: float
    epochs: int
    train_b: float
    val_b: float
    probe_a: float


def curve(base: nn.Module, lr: float, epochs: int, every: int = 50) -> list[Run]:
    model = copy.deepcopy(base)
    xb, yb = task_data("B", 12, 2, lo=0.0)  # tiny fine-tuning set: easy to overfit
    xv, yv = task_data("B", 400, 3, lo=0.0)
    xa, ya = task_data("A", 400, 4, hi=0.0)
    out = []
    for done in range(every, epochs + 1, every):
        fit(model, xb, yb, every, lr)
        out.append(Run(lr, done, mse(model, xb, yb), mse(model, xv, yv), mse(model, xa, ya)))
    return out


def probe_loss(model: nn.Module) -> float:
    return mse(model, *task_data("A", 400, 4, lo=-3.0, hi=0.0))


def best_epoch(runs: list[Run]) -> int:
    return min(runs, key=lambda r: r.val_b).epochs


def select(runs: list[Run], max_probe_a: float) -> Run | None:
    ok = [r for r in runs if r.probe_a <= max_probe_a]
    return min(ok, key=lambda r: r.val_b) if ok else None


def grid(base: nn.Module, lrs: tuple[float, ...] = (1e-4, 1e-2), epochs: int = 1500) -> list[Run]:
    return [r for lr in lrs for r in curve(base, lr, epochs, every=250)]


if __name__ == "__main__":
    for r in grid(pretrained_on_a()):
        print(r)
