"""Compare PEFT methods on a tiny Llama-style model by trainable parameters."""

from __future__ import annotations

from typing import Any

import torch

H, LAYERS, INTER, VIRTUAL, R = 64, 2, 128, 8, 8


def tiny_llama() -> Any:
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(0)
    cfg = LlamaConfig(
        vocab_size=256,
        hidden_size=H,
        intermediate_size=INTER,
        num_hidden_layers=LAYERS,
        num_attention_heads=4,
        num_key_value_heads=4,
        max_position_embeddings=64,
    )
    return LlamaForCausalLM(cfg).eval()


def configs() -> dict[str, Any]:
    from peft import IA3Config, LoraConfig, PrefixTuningConfig, PromptTuningConfig

    return {
        "prompt_tuning": PromptTuningConfig(task_type="CAUSAL_LM", num_virtual_tokens=VIRTUAL),
        "prefix_tuning": PrefixTuningConfig(task_type="CAUSAL_LM", num_virtual_tokens=VIRTUAL),
        "ia3": IA3Config(
            task_type="CAUSAL_LM",
            target_modules=["k_proj", "v_proj", "down_proj"],
            feedforward_modules=["down_proj"],
        ),
        "lora": LoraConfig(task_type="CAUSAL_LM", r=R, target_modules=["q_proj", "v_proj"]),
        "dora": LoraConfig(
            task_type="CAUSAL_LM", r=R, target_modules=["q_proj", "v_proj"], use_dora=True
        ),
    }


EXPECTED = {
    "prompt_tuning": VIRTUAL * H,
    "prefix_tuning": LAYERS * 2 * VIRTUAL * H,
    "ia3": LAYERS * (H + H + INTER),
    "lora": LAYERS * 2 * R * (H + H),
    "dora": LAYERS * 2 * (R * (H + H) + H),
}


def trainable(method: str) -> tuple[int, Any]:
    from peft import get_peft_model

    model = get_peft_model(tiny_llama(), configs()[method])
    return sum(p.numel() for p in model.parameters() if p.requires_grad), model


if __name__ == "__main__":
    for name in EXPECTED:
        print(f"{name:14} {trainable(name)[0]:>6,}")
