"""Tensors, autograd and a minimal training loop in PyTorch."""

from __future__ import annotations

import torch
from torch import nn


def derivative_of_cube(x: float) -> float:
    t = torch.tensor(x, requires_grad=True)
    (t**3).backward()
    assert t.grad is not None
    return float(t.grad)


class LinearRegression(nn.Module):
    def __init__(self, n_features: int) -> None:
        super().__init__()
        self.linear = nn.Linear(n_features, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.linear(x)


def make_data(n: int = 256, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    true_w = torch.tensor([[2.0], [-3.0]])
    x = torch.randn(n, 2, generator=g)
    y = x @ true_w + 0.5 + 0.01 * torch.randn(n, 1, generator=g)
    return x, y, true_w


def fit(
    model: nn.Module, x: torch.Tensor, y: torch.Tensor, steps: int = 300, lr: float = 0.1
) -> list[float]:
    torch.manual_seed(0)
    optimizer = torch.optim.SGD(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()
    history = []
    model.train()
    for _ in range(steps):
        loss = loss_fn(model(x), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        history.append(loss.item())
    return history


if __name__ == "__main__":
    x, y, true_w = make_data()
    model = LinearRegression(2)
    losses = fit(model, x, y)
    print(f"loss {losses[0]:.3f} -> {losses[-1]:.5f}; weights {model.linear.weight.data.tolist()}")
