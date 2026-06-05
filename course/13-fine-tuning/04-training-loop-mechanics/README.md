# Training loop mechanics

Module 13 · Fine-Tuning · lesson 4 of 10

**Goal.** AdamW, LR schedules, gradient accumulation, clipping and mixed precision explained on a toy model.

## What `trainer.train()` does for you

Every fine-tuning library wraps the same loop. Knowing its parts lets you read configs and debug runs:

- **Optimiser: AdamW** (Loshchilov and Hutter, "Decoupled Weight Decay Regularization", November 2017). Adam with weight decay applied directly to the weights rather than through the gradient. Typical fine-tuning learning rates: 1e-5 to 5e-5 for full fine-tuning, 1e-4 to 3e-4 for LoRA.
- **Learning-rate schedule**: linear **warmup** (avoid large, noisy early updates) then linear or **cosine decay**.
- **Gradient accumulation**: sum gradients over `k` micro-batches before stepping, emulating a `k×` larger batch on limited memory. Divide each micro-batch loss by `k` so the result matches the big batch.
- **Gradient clipping**: scale gradients so their global norm is at most `max_grad_norm` (often 1.0), protecting against loss spikes.
- **Mixed precision**: compute in bfloat16 (or float16 with loss scaling) while keeping master weights in float32: roughly half the activation memory and faster matrix multiplies on supporting hardware.
- **Evaluation and checkpoints**: evaluate on validation data periodically; keep the best checkpoint.

## Code

`loop.py` implements `warmup_cosine` (as a `LambdaLR` factor), a `train` function with accumulation, clipping and optional bfloat16 autocast on CPU, and a helper that proves accumulation over 4 micro-batches yields the same gradient as one batch of 4× size. Tests check the schedule shape, the accumulation equivalence, clipping and that training reduces loss on a toy regression task.

## Exercises

1. Plot the learning rate per step for warmup 10 % and 300 total steps.
2. Train with and without clipping using a deliberately huge learning rate and compare loss curves.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-training-loop-mechanics
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- AdamW (Nov 2017), mixed precision (Oct 2017)
