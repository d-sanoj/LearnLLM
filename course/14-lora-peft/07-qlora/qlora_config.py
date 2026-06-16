"""Build QLoRA configuration objects (CPU-safe) and estimate memory."""

from __future__ import annotations

from typing import Any

GPU_COMMAND = (
    "python sft_qlora.py --model HuggingFaceTB/SmolLM2-360M-Instruct --load-in-4bit "
    "--lora-r 16 --lora-alpha 32  # requires a CUDA GPU and bitsandbytes"
)


def bnb_config() -> Any:
    import torch
    from transformers import BitsAndBytesConfig

    return BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )


def lora_config() -> Any:
    from peft import LoraConfig

    return LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear", task_type="CAUSAL_LM"
    )


def weight_memory_gb(params: float, scheme: str) -> float:
    bits = {
        "bf16": 16.0,
        "int8": 8.0 + 16 / 64,
        "nf4": 4.0 + 32 / 64,
        "nf4_double": 4.0 + 8 / 64 + 32 / (64 * 256),
    }
    return params * bits[scheme] / 8 / 1e9
