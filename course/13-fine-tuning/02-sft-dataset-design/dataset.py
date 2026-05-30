"""SFT dataset validation, dedupe, filtering, grouped splitting and leakage checks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

SAMPLES = Path(__file__).with_name("sft_samples.jsonl")
BAD_PHRASES = ("as an ai language model", "i cannot browse")
Example = dict[str, Any]


def load(path: Path = SAMPLES) -> list[Example]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def validate(ex: Example) -> list[str]:
    msgs = ex.get("messages", [])
    errors = []
    roles = [m.get("role") for m in msgs]
    if not msgs:
        return ["no messages"]
    if roles[-1] != "assistant":
        errors.append("must end with an assistant turn")
    body = [r for r in roles if r != "system"]
    if "system" in roles[1:]:
        errors.append("system message must come first")
    if any(a == b for a, b in zip(body, body[1:], strict=False)) or (body and body[0] != "user"):
        errors.append("user and assistant turns must alternate, starting with user")
    if any(not str(m.get("content", "")).strip() for m in msgs):
        errors.append("empty content")
    return errors


def fingerprint(ex: Example) -> str:
    text = "\n".join(
        f"{m['role']}:{' '.join(m['content'].lower().split())}" for m in ex["messages"]
    )
    return hashlib.sha256(text.encode()).hexdigest()


def dedupe(examples: list[Example]) -> list[Example]:
    seen, out = set(), []
    for ex in examples:
        fp = fingerprint(ex)
        if fp not in seen:
            seen.add(fp)
            out.append(ex)
    return out


def quality_ok(ex: Example, max_chars: int = 4000) -> bool:
    answer = ex["messages"][-1]["content"].lower()
    return not any(p in answer for p in BAD_PHRASES) and 0 < len(answer) <= max_chars


def split_of(group: str, val_pct: int = 20, test_pct: int = 20) -> str:
    bucket = int(hashlib.md5(group.encode()).hexdigest(), 16) % 100
    if bucket < test_pct:
        return "test"
    if bucket < test_pct + val_pct:
        return "validation"
    return "train"


def prepare(examples: list[Example]) -> dict[str, list[Example]]:
    clean = [e for e in dedupe(examples) if not validate(e) and quality_ok(e)]
    splits: dict[str, list[Example]] = {"train": [], "validation": [], "test": []}
    for ex in clean:
        splits[split_of(ex.get("group", fingerprint(ex)))].append(ex)
    return splits


def leaked(train: list[Example], evaluation: list[Example]) -> list[str]:
    def prompt(e: Example) -> str:
        return " ".join(
            " ".join(m["content"].lower().split()) for m in e["messages"] if m["role"] == "user"
        )

    train_prompts = {prompt(e) for e in train}
    return [prompt(e) for e in evaluation if prompt(e) in train_prompts]
