# Evaluating a fine-tuned model

Module 13 · Fine-Tuning · lesson 8 of 10

**Goal.** Held-out evaluation, base vs tuned comparison and regression checks.

## Did fine-tuning actually help?

A falling training loss proves only that the model fits the training set. To decide whether to ship a tuned model:

1. **Held-out target evaluation**: the test split from lesson 2 (never used for training or hyperparameter choice), scored with module 12's scorers.
2. **Base vs tuned comparison** on the *same* cases: report wins, losses and ties per case, not just averages; a paired comparison removes case-difficulty noise.
3. **Regression probes**: general instructions, safety refusals, other languages, formatting; anything the base model did well that users rely on.
4. **Significance**: with small sets, a 3-point gain can be noise. A paired **sign test** on wins vs losses is simple and assumption-light.
5. **Operational checks**: latency and memory of the tuned artefact, plus output length (tuned models sometimes become terse or verbose).

Decide the ship rule **before** looking at results, for example: target score up ≥ 5 points, sign test p < 0.05, no probe category down by more than 2 points.

## Code

`compare.py` takes per-case scores for base and tuned models on target and probe sets, computes paired wins, losses and ties, an exact two-sided sign test (binomial, standard library), per-category probe deltas, and a `ship_decision` applying a pre-registered rule. Tests cover a clear win, a "win" that is not significant, and a target win blocked by a probe regression.

## Exercises

1. Add bootstrap confidence intervals for the mean score difference.
2. Run `compare.py` on outputs from the SFT model in lesson 6 scored with token F1.

## Run it

```bash
cd course/13-fine-tuning
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-evaluating-finetuned
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Evaluation practice
