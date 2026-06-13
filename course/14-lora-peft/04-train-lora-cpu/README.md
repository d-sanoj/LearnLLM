# Train a LoRA adapter on CPU

Module 14 · LoRA, QLoRA & PEFT · lesson 4 of 9

**Goal.** Short LoRA run on SmolLM2-135M; before and after generations and loss curve.

## A real LoRA run on a laptop

Now train a LoRA adapter on a real model. SmolLM2-135M-Instruct is small enough that a dozen optimiser steps on a CPU take seconds, which is enough to see the full workflow:

1. Load the base model and tokenizer.
2. Wrap with `LoraConfig(r=16, lora_alpha=32, target_modules="all-linear")`.
3. Train on prompt–completion pairs with a plain PyTorch loop (so every step is visible), masking prompt tokens as in module 13.
4. Compare generations before and after, and record the loss curve.

LoRA usually wants a **higher learning rate** than full fine-tuning (1e-4 to 1e-3), because the adapter starts at zero and has few parameters.

The task is the "pirate style" behaviour from module 13, so you can compare full SFT with LoRA: similar behaviour change, with about 3 % of the parameters trainable and a few-megabyte artefact.

## Code

`train_lora.py` contains `build_batch` (tokenisation with masking), `train` (returns losses, before/after generations and the model) and a `__main__` that also saves `loss_curve.json`. The test runs 12 steps when the model is in your local Hugging Face cache (about 10–20 s on CPU) and checks the loss drop and the new style on an unseen question.

## Exercises

1. Restrict `target_modules` to `["q_proj", "v_proj"]`: does the style still appear in 12 steps?
2. Plot the loss curve from `loss_curve.json`.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-train-lora-cpu
python train_lora.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LoRA (2021), SmolLM2 (Nov 2024)
- Care: Smoke test: 12 steps, loss 5.41 to 0.57, about 10 s on CPU.
