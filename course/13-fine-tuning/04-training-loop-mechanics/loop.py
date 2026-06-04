"""Training loop mechanics: AdamW, warmup + cosine, accumulation, clipping, bf16 autocast."""

from __future__ import annotations

import math
from collections.abc import Callable

import torch
from torch import nn


def warmup_cosine(warmup: int, total: int, min_ratio: float = 0.0) -> Callable[[int], float]:
    def factor(step: int) -> float:
        if step < warmup:
            return (step + 1) / warmup
        progress = (step - warmup) / max(1, total - warmup)
        return min_ratio + (1 - min_ratio) * 0.5 * (1 + math.cos(math.pi * min(progress, 1.0)))

    return factor


def toy_data(n: int = 256, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 8, generator=g)
    w = torch.arange(1, 9, dtype=torch.float32)
    return x, (x @ w).unsqueeze(1) + 0.1 * torch.randn(n, 1, generator=g)


def train(
    model: nn.Module,
    x: torch.Tensor,
    y: torch.Tensor,
    steps: int = 200,
    micro_batch: int = 16,
    accum: int = 2,
    lr: float = 0.3,
    max_grad_norm: float | None = 1.0,
    bf16: bool = False,
) -> list[float]:
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, warmup_cosine(steps // 10, steps))
    loss_fn = nn.MSELoss()
    losses = []
    g = torch.Generator().manual_seed(1)
    for _ in range(steps):
        opt.zero_grad()
        total = 0.0
        for _ in range(accum):
            idx = torch.randint(0, len(x), (micro_batch,), generator=g)
            with torch.autocast("cpu", dtype=torch.bfloat16, enabled=bf16):
                loss = loss_fn(model(x[idx]).float(), y[idx]) / accum
            loss.backward()
            total += loss.item()
        if max_grad_norm is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)
        opt.step()
        sched.step()
        losses.append(total)
    return losses


def grads(model: nn.Module) -> torch.Tensor:
    return torch.cat([p.grad.flatten() for p in model.parameters() if p.grad is not None])


def accumulation_matches_big_batch(seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    torch.manual_seed(seed)
    model = nn.Linear(8, 1)
    x, y = toy_data(32)
    loss_fn = nn.MSELoss()
    model.zero_grad()
    loss_fn(model(x), y).backward()
    big = grads(model).clone()
    model.zero_grad()
    for chunk_x, chunk_y in zip(x.chunk(4), y.chunk(4), strict=True):
        (loss_fn(model(chunk_x), chunk_y) / 4).backward()
    return big, grads(model).clone()
