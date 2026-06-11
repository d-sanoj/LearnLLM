# Why parameter-efficient tuning

Module 14 · LoRA, QLoRA & PEFT · lesson 1 of 9

**Goal.** Memory and storage maths: full fine-tuning vs adapters; adapter idea.

## Full fine-tuning is expensive

Training every weight of a model needs, per parameter, roughly:

| Item | Bytes per parameter (mixed precision with Adam) |
|---|---|
| Weights (bf16) | 2 |
| Gradients (bf16) | 2 |
| fp32 master weights | 4 |
| Adam moments (2 × fp32) | 8 |
| **Total** (before activations) | **≈16** |

A 7B-parameter model therefore needs about 112 GB just for training state, and every fine-tuned variant is another full copy to store and serve.

**Parameter-efficient fine-tuning (PEFT)** freezes the base model and trains a small number of new parameters. The idea goes back to **adapters** (Houlsby et al., February 2019): small bottleneck layers inserted into each transformer block. Benefits:

- gradients and optimiser state only for the small trainable set (often < 1 % of parameters),
- one shared base model plus many megabyte-sized adapters, swappable per customer or task,
- less catastrophic forgetting, because base weights do not change.

## Code

`memory_math.py` estimates training memory and adapter storage for full fine-tuning vs a PEFT method, given parameter counts and the share of trainable parameters, and counts LoRA parameters for a transformer configuration. Tests check the numbers for a 7B model and a SmolLM2-sized model.

## Exercises

1. Add activation memory as a function of batch size, sequence length and hidden size.
2. Compute how many LoRA adapters fit in the storage of one full 7B copy.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-why-peft
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Adapters (Houlsby et al., Feb 2019)
