"""LoRA from scratch: a frozen linear layer plus a trainable low-rank update."""

from __future__ import annotations

import math

import torch
from torch import nn


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int = 8, alpha: float = 16.0) -> None:
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)
        self.r, self.scaling = r, alpha / r
        self.A = nn.Parameter(torch.empty(r, base.in_features))
        self.B = nn.Parameter(torch.zeros(base.out_features, r))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))

    def delta(self) -> torch.Tensor:
        return (self.B @ self.A) * self.scaling

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scaling

    @torch.no_grad()
    def merge(self) -> nn.Linear:
        merged = nn.Linear(
            self.base.in_features, self.base.out_features, bias=self.base.bias is not None
        )
        merged.weight.copy_(self.base.weight + self.delta())
        if self.base.bias is not None:
            merged.bias.copy_(self.base.bias)
        return merged


def trainable(module: nn.Module) -> int:
    return sum(p.numel() for p in module.parameters() if p.requires_grad)


def fit_low_rank_target(
    rank: int = 4, r: int = 4, d: int = 32, steps: int = 800, seed: int = 0
) -> float:
    """Train LoRA so the layer matches W + a random rank-`rank` update; return final MSE."""
    torch.manual_seed(seed)
    base = nn.Linear(d, d)
    target_delta = torch.randn(d, rank) @ torch.randn(rank, d) * 0.1
    layer = LoRALinear(base, r=r, alpha=r)
    opt = torch.optim.Adam([layer.A, layer.B], lr=1e-2)
    for _ in range(steps):
        x = torch.randn(64, d)
        with torch.no_grad():
            y = base(x) + x @ target_delta.T
        loss = nn.functional.mse_loss(layer(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return float(loss)
