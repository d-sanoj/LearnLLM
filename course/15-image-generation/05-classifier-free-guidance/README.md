# Conditioning and guidance

Module 15 · Image Generation · lesson 5 of 9

**Goal.** Class-conditional tiny diffusion with classifier-free guidance scale sweep.

## Steering generation with a condition

Text-to-image models must follow the prompt. **Classifier-free guidance** (CFG; Ho and Salimans, July 2022) trains one network both *with* the condition `c` and *without* it (by randomly dropping `c` during training, e.g. 10 % of the time). At sampling time it extrapolates away from the unconditional prediction:

`ε̃ = ε(x_t, ∅) + w · ( ε(x_t, c) − ε(x_t, ∅) )`

- `w = 1`: plain conditional sampling.
- `w > 1` (Stable Diffusion defaults to about 7.5): samples match the condition more strongly but become less diverse and, at high values, over-saturated.
- Negative prompts replace `∅` with an embedding of what you do *not* want.

The cost is two network evaluations per step (batched together in practice).

## Code

`cfg.py` uses data from a two-class Gaussian mixture (class 0 near −2, class 1 near +2), for which both the conditional and the unconditional optimal noise predictors have closed forms, then runs DDIM with guidance. A sweep over `w` reports **class accuracy** (share of samples on the requested side) and **diversity** (standard deviation within the class). Tests check accuracy rises and diversity falls with `w`, and that `w = 0` reproduces unconditional sampling.

## Exercises

1. Implement a negative condition: guide away from class 1 instead of towards class 0.
2. Add condition dropout to the tiny DDPM from lesson 3 using digit labels, and sample digit "3".

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 05-classifier-free-guidance
python cfg.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Classifier-free guidance (Dec 2021 workshop, arXiv Jul 2022)
