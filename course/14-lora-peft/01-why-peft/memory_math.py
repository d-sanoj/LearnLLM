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


def full_finetune_bytes(params: float, p: Precision = MIXED_ADAM) -> float:
    return params * (p.weights + p.grads + p.master + p.optimizer)


def peft_bytes(params: float, trainable: float, p: Precision = MIXED_ADAM) -> float:
    """Frozen base in bf16 plus full training state only for trainable parameters."""
    return params * p.weights + trainable * (p.weights + p.grads + p.master + p.optimizer)


def lora_params(hidden: int, layers: int, rank: int, matrices_per_layer: int = 4) -> int:
    """LoRA adds A (r x d) and B (d x r) per adapted square d x d matrix."""
    return layers * matrices_per_layer * 2 * hidden * rank


def adapter_storage_mb(trainable: int, bytes_per_param: int = 2) -> float:
    return trainable * bytes_per_param / 1e6
