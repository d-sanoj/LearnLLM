"""Cached versus uncached causal attention decoding."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import torch
from torch import nn


@dataclass
class KVCache:
    keys: list[torch.Tensor] = field(default_factory=list)
    values: list[torch.Tensor] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.keys)

    def append(self, k: torch.Tensor, v: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        self.keys.append(k)
        self.values.append(v)
        return torch.stack(self.keys, dim=0), torch.stack(self.values, dim=0)


class OneLayerAttention(nn.Module):
    def __init__(self, d: int) -> None:
        super().__init__()
        self.q, self.k, self.v = nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d)
        self.d = d

    def forward_full(self, x: torch.Tensor) -> torch.Tensor:
        """x: (n, d). Recompute K and V for every position."""
        q, k, v = self.q(x), self.k(x), self.v(x)
        scores = q @ k.T / math.sqrt(self.d)
        mask = torch.tril(torch.ones(len(x), len(x), dtype=torch.bool))
        return torch.softmax(scores.masked_fill(~mask, float("-inf")), dim=-1) @ v

    def forward_step(self, x_t: torch.Tensor, cache: KVCache) -> torch.Tensor:
        """x_t: (d,). Compute K and V only for the new token."""
        keys, values = cache.append(self.k(x_t), self.v(x_t))
        scores = keys @ self.q(x_t) / math.sqrt(self.d)
        return torch.softmax(scores, dim=0) @ values


def cache_bytes(
    layers: int, kv_heads: int, head_dim: int, seq_len: int, batch: int = 1, bytes_per: int = 2
) -> int:
    return 2 * layers * kv_heads * head_dim * seq_len * batch * bytes_per
