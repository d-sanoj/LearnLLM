# Train a tiny DDPM on CPU

Module 15 · Image Generation · lesson 3 of 9

**Goal.** Small U-Net-style denoiser trained on 8x8 digits; loss falls and samples are saved.

## Training a denoiser

The DDPM training objective is strikingly simple:

```text
x0  ~ data,   t ~ Uniform{0..T-1},   ε ~ N(0, I)
x_t = sqrt(ᾱ_t)·x0 + sqrt(1−ᾱ_t)·ε
loss = ‖ ε − ε_θ(x_t, t) ‖²
```

The network `ε_θ` sees a noisy image and the timestep (through a sinusoidal **time embedding**, as in transformers) and predicts the noise. Image models use a **U-Net**: a convolutional encoder–decoder with skip connections; ours is a tiny two-level version for 8×8 digits.

**Sampling** (ancestral DDPM) runs the reverse chain from pure noise:

`x_{t-1} = 1/sqrt(α_t) · ( x_t − β_t/sqrt(1−ᾱ_t) · ε_θ(x_t, t) ) + σ_t · z`

for `t = T-1 … 0`, with `σ_t² = β_t` and no noise at the last step.

## Code

- `ddpm.py`: schedule buffers, the tiny U-Net with time embedding, `loss` and `sample`.
- `train_ddpm.py`: trains on scikit-learn's 8×8 digits (about a minute on CPU for the default settings) and saves a grid of samples to `samples.png`.

Tests train briefly and check that the loss falls clearly below the 1.0 of a model that predicts zero noise, that sampling is reproducible with a seed and produces images in a plausible range.

## Exercises

1. Train longer (5,000 steps) and inspect `samples.png`.
2. Switch to the cosine schedule from lesson 2 and compare sample quality.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 03-tiny-ddpm-train
python train_ddpm.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DDPM (Jun 2020), U-Net (May 2015)
