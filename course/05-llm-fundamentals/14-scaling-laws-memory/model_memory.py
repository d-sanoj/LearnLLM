"""Back-of-the-envelope model size, memory and compute estimates."""

from __future__ import annotations

BYTES_PER_PARAM = {"fp32": 4.0, "bf16": 2.0, "fp16": 2.0, "int8": 1.0, "int4": 0.5}
GIB = 1024**3


def gpt_params(n_layers: int, d_model: int, vocab: int, context: int) -> int:
    """GPT-2 style: tied embeddings, learned positions, biases, two LayerNorms per block."""
    per_block = 12 * d_model**2 + 13 * d_model
    return vocab * d_model + context * d_model + n_layers * per_block + 2 * d_model


def weights_bytes(params: int, dtype: str = "bf16") -> float:
    try:
        return params * BYTES_PER_PARAM[dtype]
    except KeyError:
        raise ValueError(f"unknown dtype {dtype!r}") from None


def adam_training_bytes(params: int) -> int:
    """Mixed precision Adam: 2 (fp16 weights) + 2 (grads) + 4 (fp32 master) + 4 + 4 (moments)."""
    return 16 * params


def kv_cache_bytes(
    layers: int, kv_heads: int, head_dim: int, tokens: int, batch: int = 1, bytes_per: int = 2
) -> int:
    return 2 * layers * kv_heads * head_dim * tokens * batch * bytes_per


def chinchilla_tokens(params: int) -> int:
    return 20 * params


def training_flops(params: int, tokens: int) -> float:
    return 6.0 * params * tokens


def fits(params: int, dtype: str, gpu_gib: float, overhead: float = 1.2) -> bool:
    """Rough check that inference weights plus ~20% overhead fit in GPU memory."""
    return weights_bytes(params, dtype) * overhead <= gpu_gib * GIB


if __name__ == "__main__":
    n = 7_000_000_000
    print(
        f"7B weights bf16: {weights_bytes(n) / GIB:.1f} GiB; Adam training: {adam_training_bytes(n) / GIB:.0f} GiB"
    )
