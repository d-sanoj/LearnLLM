"""Load a small pretrained causal language model on CPU and inspect it."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.utils import logging as hf_logging

MODEL_ID = "HuggingFaceTB/SmolLM2-135M"
hf_logging.disable_progress_bar()


@lru_cache(maxsize=1)
def load(model_id: str = MODEL_ID) -> tuple[Any, Any]:
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(model_id, dtype=torch.float32)
    return tokenizer, model.eval()


def generate(prompt: str, max_new_tokens: int = 20, do_sample: bool = False, seed: int = 0) -> str:
    tokenizer, model = load()
    torch.manual_seed(seed)
    inputs = tokenizer(prompt, return_tensors="pt")
    with torch.no_grad():
        out = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=do_sample,
            pad_token_id=tokenizer.eos_token_id,
        )
    return str(tokenizer.decode(out[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True))


def logits_for(prompt: str) -> torch.Tensor:
    tokenizer, model = load()
    with torch.no_grad():
        return model(**tokenizer(prompt, return_tensors="pt")).logits


def next_token_distribution(prompt: str, k: int = 5) -> list[tuple[str, float]]:
    tokenizer, _ = load()
    probs = torch.softmax(logits_for(prompt)[0, -1], dim=-1)
    values, ids = probs.topk(k)
    return [(tokenizer.decode([int(i)]), float(v)) for v, i in zip(values, ids, strict=True)]


def count_parameters() -> int:
    _, model = load()
    return sum(p.numel() for p in model.parameters())


if __name__ == "__main__":
    print(next_token_distribution("The capital of France is"))
    print(generate("The three most common IT support requests are"))
