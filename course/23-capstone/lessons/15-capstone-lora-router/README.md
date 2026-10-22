# LoRA intent router

Module 23 · Capstone: AI Support Platform · lesson 15 of 22

**Goal.** Small LoRA-tuned intent classifier with a dry-run path and eval gate.

## A small model for a small job

Not every step needs a large model. Routing a message to an **intent** (billing, technical, shipping, account, other) happens on every request, so it should be fast and cheap. Modules 13 and 14 fine-tuned models with **LoRA** (Hu et al., 2021) through Hugging Face **PEFT**; here the same technique trains a tiny sequence classifier:

- `train/train_router_lora.py` builds a `LlamaForSequenceClassification`, wraps it with a PEFT `LoraConfig` (`task_type=SEQ_CLS`, rank 8 on `q_proj` and `v_proj`; the classification head is trained fully), trains it on labelled examples and saves only the **adapter**.
- **Dry-run path:** `--dry-run` uses a tiny randomly initialised model (2 layers, hidden size 64) and a hashing tokenizer, so the whole pipeline (build, train, evaluate, save, load) runs on a CPU in seconds, offline. Training a real router uses a pretrained small model (for example SmolLM2-135M) and is best done on a GPU; this box only runs the dry run.
- **Evaluation gate:** the trained router must beat the **keyword baseline** on held-out examples, or the script exits non-zero and the adapter is not promoted (module 21's registry idea).

`intent_router.py` serves predictions: if a model is loaded and confident (softmax probability ≥ `min_confidence`), its label is used; otherwise the keyword router decides. The platform therefore always works, with or without the model.

## Exercises

1. Train with `--base HuggingFaceTB/SmolLM2-135M` and its tokenizer on a GPU and compare accuracy with the dry run.
2. Use the router to choose the agent's first tool and measure how often it saves a search step.

## Run it

```bash
cd course/23-capstone/project
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -e '.[dev]'
make check     # ruff + mypy + pytest
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LoRA, PEFT (2021, 2023)
- Care: Training uses a tiny model on CPU; larger runs are GPU-only.
