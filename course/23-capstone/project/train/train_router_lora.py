"""Train a LoRA intent router. --dry-run trains a tiny random model on CPU in seconds."""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path
from typing import Any

import torch
from peft import LoraConfig, PeftModel, TaskType, get_peft_model
from transformers import LlamaConfig, LlamaForSequenceClassification

from support_platform.intent_router import INTENTS, LABELLED, hash_tokenize, keyword_route

VOCAB = 1024


def tiny_config() -> LlamaConfig:
    config = LlamaConfig(
        vocab_size=VOCAB,
        hidden_size=64,
        intermediate_size=128,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=4,
        max_position_embeddings=64,
        pad_token_id=0,
    )
    config.num_labels = len(INTENTS)
    return config


def build_model(seed: int = 0) -> Any:
    torch.manual_seed(seed)
    base = LlamaForSequenceClassification(tiny_config())
    lora = LoraConfig(
        task_type=TaskType.SEQ_CLS,
        r=8,
        lora_alpha=16,
        lora_dropout=0.0,
        target_modules=["q_proj", "v_proj"],
    )
    return get_peft_model(base, lora)


def split(seed: int = 0) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    by_label: dict[str, list[tuple[str, str]]] = {}
    for text, label in LABELLED:
        by_label.setdefault(label, []).append((text, label))
    rng, train, test = random.Random(seed), [], []
    for items in by_label.values():
        items = items[:]
        rng.shuffle(items)
        train += items[2:]
        test += items[:2]
    return train, test


def train(
    model: Any, data: list[tuple[str, str]], epochs: int = 30, lr: float = 5e-3
) -> list[float]:
    batch = hash_tokenize([t for t, _ in data])
    labels = torch.tensor([INTENTS.index(lbl) for _, lbl in data])
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    model.train()
    losses = []
    for _ in range(epochs):
        opt.zero_grad()
        loss = model(**batch, labels=labels).loss
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return losses


def accuracy(model: Any, data: list[tuple[str, str]]) -> float:
    model.eval()
    with torch.no_grad():
        preds = model(**hash_tokenize([t for t, _ in data])).logits.argmax(-1).tolist()
    return sum(INTENTS[p] == lbl for p, (_, lbl) in zip(preds, data, strict=True)) / len(data)


def load_adapter(path: Path) -> Any:
    torch.manual_seed(0)  # the frozen base must match the one the adapter was trained on
    return PeftModel.from_pretrained(LlamaForSequenceClassification(tiny_config()), str(path))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--out", type=Path, default=Path("artifacts/router-lora"))
    args = ap.parse_args(argv)
    model = build_model()
    train_set, test_set = split()
    losses = train(
        model,
        train_set[:10] if args.dry_run else train_set,
        epochs=3 if args.dry_run else args.epochs,
    )
    trainable, total = model.get_nb_trainable_parameters()
    report = {
        "loss_first": losses[0],
        "loss_last": losses[-1],
        "trainable_params": trainable,
        "total_params": total,
        "model_accuracy": accuracy(model, test_set),
        "baseline_accuracy": sum(keyword_route(t) == lbl for t, lbl in test_set) / len(test_set),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(args.out))
    (args.out / "report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if args.dry_run:
        return 0
    return 0 if report["model_accuracy"] >= report["baseline_accuracy"] else 1


if __name__ == "__main__":
    sys.exit(main())
