"""LoRA via Hugging Face PEFT on a tiny randomly initialised Llama-style model."""

from __future__ import annotations

from typing import Any

import torch

HIDDEN, LAYERS, INTER, VOCAB = 64, 2, 128, 256


def tiny_llama(seed: int = 0) -> Any:
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(seed)
    cfg = LlamaConfig(
        vocab_size=VOCAB,
        hidden_size=HIDDEN,
        intermediate_size=INTER,
        num_hidden_layers=LAYERS,
        num_attention_heads=4,
        num_key_value_heads=4,
        max_position_embeddings=128,
    )
    return LlamaForCausalLM(cfg).eval()


def with_lora(model: Any, targets: list[str] | str, r: int = 8, alpha: int = 16) -> Any:
    from peft import LoraConfig, get_peft_model

    cfg = LoraConfig(
        r=r, lora_alpha=alpha, lora_dropout=0.0, target_modules=targets, task_type="CAUSAL_LM"
    )
    return get_peft_model(model, cfg)


def counts(model: Any) -> tuple[int, int]:
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    return trainable, total


def expected_qv(r: int = 8) -> int:
    """q_proj and v_proj are HIDDEN x HIDDEN here (4 heads, no GQA): 2 * r * (in + out) each layer."""
    return LAYERS * 2 * r * (HIDDEN + HIDDEN)


if __name__ == "__main__":
    for targets in (["q_proj", "v_proj"], "all-linear"):
        t, n = counts(with_lora(tiny_llama(), targets))
        print(targets, f"{t:,} / {n:,} trainable ({t / n:.2%})")
