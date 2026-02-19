"""Train the character-level GPT on data.txt and save a checkpoint."""

from __future__ import annotations

import copy
import math
from pathlib import Path
from typing import Any

import torch

from tiny_gpt import CharTokenizer, Config, TinyGPT

DATA = Path(__file__).with_name("data.txt")


def batches(
    data: torch.Tensor, context: int, batch_size: int, g: torch.Generator
) -> tuple[torch.Tensor, torch.Tensor]:
    starts = torch.randint(0, len(data) - context - 1, (batch_size,), generator=g)
    x = torch.stack([data[s : s + context] for s in starts])
    y = torch.stack([data[s + 1 : s + context + 1] for s in starts])
    return x, y


def train(
    text: str,
    cfg_overrides: dict[str, Any] | None = None,
    steps: int = 600,
    batch_size: int = 32,
    lr: float = 3e-3,
    seed: int = 0,
) -> tuple[TinyGPT, CharTokenizer, dict[str, list[float]]]:
    torch.manual_seed(seed)
    tok = CharTokenizer(text)
    data = torch.tensor(tok.encode(text), dtype=torch.long)
    split = int(0.9 * len(data))
    train_data, val_data = data[:split], data[split:]
    overrides: dict[str, Any] = {"dropout": 0.1, **(cfg_overrides or {})}
    cfg = Config(vocab_size=tok.vocab_size, **overrides)
    model = TinyGPT(cfg)
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    g = torch.Generator().manual_seed(seed)
    history: dict[str, list[float]] = {"train": [], "val": [], "best_step": []}
    best_val, best_state = math.inf, copy.deepcopy(model.state_dict())
    for step in range(steps):
        model.train()
        x, y = batches(train_data, cfg.context, batch_size, g)
        _, loss = model(x, y)
        assert loss is not None
        opt.zero_grad()
        loss.backward()
        opt.step()
        history["train"].append(loss.item())
        if step % 50 == 0 or step == steps - 1:
            model.eval()
            with torch.no_grad():
                vx, vy = batches(val_data, cfg.context, batch_size, g)
                val = float(model(vx, vy)[1])  # type: ignore[arg-type]
            history["val"].append(val)
            if val < best_val:  # early stopping: remember the best weights seen so far
                best_val, best_state = val, copy.deepcopy(model.state_dict())
                history["best_step"] = [float(step)]
    model.load_state_dict(best_state)
    return model.eval(), tok, history


def save_checkpoint(path: Path, model: TinyGPT, tok: CharTokenizer) -> None:
    torch.save(
        {"config": model.cfg.to_dict(), "chars": tok.chars, "state": model.state_dict()}, path
    )


def load_checkpoint(path: Path) -> tuple[TinyGPT, CharTokenizer]:
    ckpt = torch.load(path, weights_only=True)
    tok = CharTokenizer("".join(ckpt["chars"]))
    model = TinyGPT(Config(**ckpt["config"]))
    model.load_state_dict(ckpt["state"])
    return model.eval(), tok


if __name__ == "__main__":
    text = DATA.read_text()
    model, tok, hist = train(text)
    print(f"baseline ln(V) = {math.log(tok.vocab_size):.2f}")
    print(
        f"train {hist['train'][0]:.2f} -> {hist['train'][-1]:.2f}; best val {min(hist['val']):.2f}"
    )
    print(f"kept weights from step {int(hist['best_step'][0])} (early stopping)")
    save_checkpoint(Path("tiny_gpt.pt"), model, tok)
    start = torch.tensor([tok.encode("The ")])
    print(tok.decode(model.generate(start, 200, temperature=0.8)[0].tolist()))
