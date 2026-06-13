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


def train(steps: int = 12, lr: float = 1e-3, seed: int = 0) -> tuple[list[float], str, str, Any]:
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.manual_seed(seed)
    tok = AutoTokenizer.from_pretrained(MODEL)
    base = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
    before = generate(base, tok, "How do I bake bread?")
    model = get_peft_model(
        base,
        LoraConfig(
            r=16,
            lora_alpha=32,
            lora_dropout=0.0,
            target_modules="all-linear",
            task_type="CAUSAL_LM",
        ),
    )
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    batch = build_batch(tok, PAIRS)
    losses = []
    model.train()
    for _ in range(steps):
        loss = model(**batch).loss
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(float(loss))
    return losses, before, generate(model, tok, "How do I bake bread?"), model


if __name__ == "__main__":
    losses, before, after, _ = train()
    Path(__file__).with_name("loss_curve.json").write_text(
        json.dumps([round(x, 4) for x in losses])
    )
    print(f"loss {losses[0]:.2f} -> {losses[-1]:.2f}\nbefore: {before}\nafter:  {after}")
