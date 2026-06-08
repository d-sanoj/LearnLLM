# Hyperparameters, overfitting and forgetting

Module 13 · Fine-Tuning · lesson 7 of 10

**Goal.** Mini sweep over learning rate and epochs; detect overfitting and forgetting on a probe set.

## Two ways fine-tuning goes wrong

**Overfitting**: with small datasets, training loss keeps falling while validation loss turns upward; the model memorises examples instead of learning the pattern. Remedies: fewer epochs, a lower learning rate, more or more diverse data, early stopping on validation loss, regularisation (weight decay, dropout, LoRA's low rank).

**Catastrophic forgetting** (documented for neural networks long before LLMs; Kirkpatrick et al.'s elastic weight consolidation paper, December 2016, is the classic reference): training on task B degrades task A. For LLMs that means a model tuned on support tickets may get worse at general instructions, other languages or safety behaviour. Remedies: lower learning rates, fewer steps, mixing in some general data ("replay"), parameter-efficient methods that leave base weights frozen (module 14), and always evaluating a **probe set** of general capabilities alongside the target task.

**Mini sweeps.** Because both failures depend on learning rate and duration, run a small grid (for example 3 learning rates × 3 epoch counts), and choose by validation loss *and* probe-set retention, not by training loss.

## Code

`sweep.py` uses a small PyTorch MLP so the experiment runs in seconds: task A and task B are two related regression problems. It pre-trains on A, then fine-tunes on a tiny B training set across a grid of learning rates and epochs, recording train loss, B validation loss and A probe loss. Helpers detect the overfitting epoch (validation minimum) and pick the best configuration under a forgetting budget. Tests check that long training overfits, that high learning rates forget more, and that the selection respects the budget.

## Exercises

1. Add "replay": mix 20 % task-A examples into fine-tuning and measure forgetting again.
2. Add weight decay to the grid.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-overfitting-forgetting
python sweep.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Elastic Weight Consolidation (Dec 2016)
