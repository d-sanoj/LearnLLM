"""A short SFT run on SmolLM2-135M-Instruct with TRL: teach a pirate answering style."""

from __future__ import annotations

import tempfile
from typing import Any

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"

PAIRS = [
    ("What is the capital of France?", "Paris it be."),
    ("How do I reset my password?", "Click 'forgot password', arr."),
    ("What time is it?", "Time to set sail."),
    ("Recommend a book.", "Treasure Island, arr."),
    ("How tall is Everest?", "Near 8849 metres, arr."),
    ("What is Python?", "A fine language, arr."),
    ("Tell me about cats.", "Ship cats be loyal."),
    ("How do I boil an egg?", "Boil it nine minutes, arr."),
]


def build_rows() -> list[dict[str, Any]]:
    return [
        {
            "prompt": [{"role": "user", "content": q}],
            "completion": [{"role": "assistant", "content": f"Ahoy matey! {a}"}],
        }
        for q, a in PAIRS
    ]


def generate(model: Any, tok: Any, question: str, max_new_tokens: int = 12) -> str:
    model.eval()
    text = tok.apply_chat_template(
        [{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True
    )
    ids = tok(text, return_tensors="pt", add_special_tokens=False)
    out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False)
    return str(tok.decode(out[0][ids["input_ids"].shape[1] :], skip_special_tokens=True))


def train(steps: int = 24, seed: int = 0) -> tuple[list[float], str, str]:
    from datasets import Dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
    from trl import SFTConfig, SFTTrainer

    set_seed(seed)
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL)
    before = generate(model, tok, "How do I bake bread?")
    with tempfile.TemporaryDirectory() as out:
        cfg = SFTConfig(
            output_dir=out,
            max_steps=steps,
            per_device_train_batch_size=4,
            learning_rate=1e-4,
            lr_scheduler_type="constant",
            logging_steps=1,
            save_strategy="no",
            report_to=[],
            use_cpu=True,
            seed=seed,
        )
        trainer = SFTTrainer(
            model=model,
            args=cfg,
            train_dataset=Dataset.from_list(build_rows() * 3),
            processing_class=tok,
        )
        trainer.train()
    losses = [float(h["loss"]) for h in trainer.state.log_history if "loss" in h]
    return losses, before, generate(model, tok, "How do I bake bread?")


if __name__ == "__main__":
    losses, before, after = train()
    print(f"loss {losses[0]:.2f} -> {losses[-1]:.2f}")
    print("before:", before)
    print("after: ", after)
