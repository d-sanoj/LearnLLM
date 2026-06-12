# LoRA from scratch

Module 14 · LoRA, QLoRA & PEFT · lesson 2 of 9

**Goal.** Low-rank update W + BA in PyTorch; rank, alpha, initialisation; merge equals unmerged.

## Low-rank adaptation

**LoRA** (Hu et al., June 2021) observes that the weight *update* during fine-tuning has low intrinsic rank. Instead of learning a full `ΔW` (d_out × d_in), learn two thin matrices:

`h = W x + (α / r) · B A x`, with `A ∈ R^{r×d_in}`, `B ∈ R^{d_out×r}`, `r ≪ d`.

- `W` is frozen; only `A` and `B` train.
- **Initialisation**: `A` random (Kaiming-uniform), `B` zeros, so at step 0 the adapted layer equals the original exactly.
- **Scaling** `α / r` keeps the update magnitude comparable when you change `r`.
- **Merging**: after training, `W' = W + (α/r)·B A` is a plain linear layer: zero inference overhead. Unmerged adapters can be swapped at runtime instead.

Typical choices: `r` 8–64, `α` = r or 2r, applied to attention projections (`q_proj`, `v_proj`, often all linear layers).

## Code

`lora_linear.py` implements `LoRALinear` wrapping an `nn.Linear`, with `merge()` returning a plain layer. Tests check zero initial delta, that only A and B are trainable, the parameter count, that merged and unmerged outputs match after training, and that a rank-r update fits a rank-r target almost perfectly.

## Exercises

1. Add dropout on the LoRA input path, as the paper and PEFT do.
2. Fit a rank-8 target with r = 2, 4, 8 and plot the residual error.

## Run it

```bash
cd course/14-lora-peft
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-lora-from-scratch
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- LoRA (Jun 17 2021)
