"""Save, inspect, reload, switch and merge LoRA adapters."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import torch
from safetensors import safe_open


def tiny_llama(seed: int = 0) -> Any:
    from transformers import LlamaConfig, LlamaForCausalLM

    torch.manual_seed(seed)
    cfg = LlamaConfig(
        vocab_size=256,
        hidden_size=64,
        intermediate_size=128,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=4,
        max_position_embeddings=64,
    )
    return LlamaForCausalLM(cfg).eval()


def make_adapter(base: Any, name: str, seed: int) -> Any:
    from peft import LoraConfig, PeftModel, get_peft_model

    model: Any
    cfg = LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj"], lora_dropout=0.0)
    if isinstance(base, PeftModel):
        base.add_adapter(name, cfg)
        model = base
    else:
        model = get_peft_model(base, cfg, adapter_name=name)
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for n, p in model.named_parameters():
            if f"lora_B.{name}" in n:
                p.copy_(torch.randn(p.shape, generator=g) * 0.5)
    return model


def save_both(out: Path) -> dict[str, Path]:
    model = make_adapter(tiny_llama(), "support", seed=1)
    model = make_adapter(model, "legal", seed=2)
    model.save_pretrained(out)  # adapters not named "default" go to subfolders by name
    return {"support": out / "support", "legal": out / "legal"}


def tensor_names(adapter_dir: Path) -> list[str]:
    with safe_open(str(adapter_dir / "adapter_model.safetensors"), framework="pt") as f:
        return sorted(f.keys())


def load_with_both(paths: dict[str, Path]) -> Any:
    from peft import PeftModel

    model: Any = PeftModel.from_pretrained(
        tiny_llama(), str(paths["support"]), adapter_name="support"
    )
    model.load_adapter(str(paths["legal"]), adapter_name="legal")
    return model.eval()


def logits(model: Any, ids: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return model(ids).logits
