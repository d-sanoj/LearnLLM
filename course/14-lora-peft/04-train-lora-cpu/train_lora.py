"""Train a LoRA adapter on SmolLM2-135M-Instruct on CPU with a plain PyTorch loop."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import torch

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
PAIRS = [
    ("What is the capital of France?", "Paris it be."),
    ("How do I reset my password?", "Click 'forgot password', arr."),
    ("Recommend a book.", "Treasure Island, arr."),
    ("What is Python?", "A fine language, arr."),
    ("Tell me about cats.", "Ship cats be loyal."),
    ("How do I boil an egg?", "Boil it nine minutes, arr."),
    ("How tall is Everest?", "Near 8849 metres, arr."),
    ("What time is it?", "Time to set sail."),
]


def build_batch(tok: Any, pairs: list[tuple[str, str]]) -> dict[str, torch.Tensor]:
    rows = []
    for q, a in pairs:
        prompt = tok.apply_chat_template(
            [{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True
        )
        p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
        a_ids = tok(f"Ahoy matey! {a}<|im_end|>", add_special_tokens=False)["input_ids"]
        rows.append((p_ids + a_ids, [-100] * len(p_ids) + a_ids))
    width = max(len(r[0]) for r in rows)
    pad = tok.pad_token_id if tok.pad_token_id is not None else 0
    ids = torch.tensor([r[0] + [pad] * (width - len(r[0])) for r in rows])
    labels = torch.tensor([r[1] + [-100] * (width - len(r[1])) for r in rows])
    mask = torch.tensor([[1] * len(r[0]) + [0] * (width - len(r[0])) for r in rows])
    return {"input_ids": ids, "labels": labels, "attention_mask": mask}


def generate(model: Any, tok: Any, question: str) -> str:
    model.eval()
    text = tok.apply_chat_template(
        [{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True
    )
    ids = tok(text, return_tensors="pt", add_special_tokens=False)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=10, do_sample=False)
    return str(tok.decode(out[0][ids["input_ids"].shape[1] :], skip_special_tokens=True))
