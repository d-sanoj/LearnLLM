"""A tiny DDPM for 8x8 images: schedule, U-Net denoiser, loss and ancestral sampling."""

from __future__ import annotations

import math

import torch
import torch.nn.functional as F
from torch import nn


class Schedule:
    def __init__(self, T: int = 200, start: float = 1e-4, end: float = 0.05) -> None:
        self.T = T
        self.betas = torch.linspace(start, end, T)
        self.alphas = 1 - self.betas
        self.alpha_bar = torch.cumprod(self.alphas, 0)


def time_embedding(t: torch.Tensor, dim: int = 32) -> torch.Tensor:
    half = dim // 2
    freqs = torch.exp(-math.log(10_000) * torch.arange(half) / half)
    args = t.float()[:, None] * freqs[None]
    return torch.cat([args.sin(), args.cos()], dim=1)


class TinyUNet(nn.Module):
    def __init__(self, ch: int = 32, tdim: int = 32) -> None:
        super().__init__()
        self.tdim = tdim
        self.t_mlp = nn.Sequential(nn.Linear(tdim, ch * 2), nn.SiLU(), nn.Linear(ch * 2, ch * 2))
        self.down1 = nn.Conv2d(1, ch, 3, padding=1)
        self.down2 = nn.Conv2d(ch, ch * 2, 3, stride=2, padding=1)  # 8x8 -> 4x4
        self.mid = nn.Conv2d(ch * 2, ch * 2, 3, padding=1)
        self.up = nn.ConvTranspose2d(ch * 2, ch, 4, stride=2, padding=1)  # 4x4 -> 8x8
        self.out = nn.Conv2d(ch * 2, 1, 3, padding=1)

    def forward(self, x: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        h1 = F.silu(self.down1(x))
        h2 = F.silu(self.down2(h1))
        h2 = h2 + self.t_mlp(time_embedding(t, self.tdim))[:, :, None, None]
        h2 = F.silu(self.mid(h2))
        u = F.silu(self.up(h2))
        return self.out(torch.cat([u, h1], dim=1))  # skip connection


def loss(model: nn.Module, x0: torch.Tensor, sched: Schedule) -> torch.Tensor:
    t = torch.randint(0, sched.T, (x0.shape[0],))
    eps = torch.randn_like(x0)
    ab = sched.alpha_bar[t][:, None, None, None]
    xt = ab.sqrt() * x0 + (1 - ab).sqrt() * eps
    return F.mse_loss(model(xt, t), eps)


@torch.no_grad()
def sample(model: nn.Module, sched: Schedule, n: int, seed: int = 0) -> torch.Tensor:
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 1, 8, 8, generator=g)
    for t in reversed(range(sched.T)):
        tt = torch.full((n,), t)
        eps = model(x, tt)
        a, ab, b = sched.alphas[t], sched.alpha_bar[t], sched.betas[t]
        x = (x - b / (1 - ab).sqrt() * eps) / a.sqrt()
        if t > 0:
            x = x + b.sqrt() * torch.randn(x.shape, generator=g)
    return x.clamp(-1, 1)
