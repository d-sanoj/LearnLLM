"""Memory and storage maths for full fine-tuning vs parameter-efficient methods."""

from __future__ import annotations

from dataclasses import dataclass

GB = 1e9


@dataclass(frozen=True)
class Precision:
    weights: int = 2  # bf16
    grads: int = 2
    master: int = 4  # fp32 copy
    optimizer: int = 8  # Adam m and v in fp32


MIXED_ADAM = Precision()
