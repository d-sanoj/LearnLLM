# Samplers: DDPM vs DDIM

Module 15 · Image Generation · lesson 4 of 9

**Goal.** Deterministic DDIM sampling with fewer steps; quality vs steps measured.

## Fewer steps, same model

Ancestral DDPM sampling needs as many steps as training used (often 1,000). **DDIM** (Song, Meng and Ermon, October 2020) showed that the same trained noise predictor defines a family of samplers. With `η = 0` the sampler is **deterministic**:

```text
x̂0      = (x_t − sqrt(1−ᾱ_t)·ε_θ) / sqrt(ᾱ_t)
x_{t'}  = sqrt(ᾱ_{t'})·x̂0 + sqrt(1−ᾱ_{t'})·ε_θ          (t' < t, any sub-sequence of steps)
```

So you can jump over many steps: 20–50 DDIM steps often look close to 1,000 DDPM steps. Determinism also means the same starting noise always produces the same image, enabling latent interpolation and image editing by inversion. `η = 1` adds noise back and recovers DDPM-like behaviour.

**Isolating the sampler.** To measure sampler error without model error, this lesson uses data from a known Gaussian, for which the *optimal* noise predictor has a closed form. Any remaining error comes from the sampler and its number of steps.

## Code

`samplers.py` provides the exact ε-predictor for `N(μ, s²)` data, `ddpm_sample` and `ddim_sample(steps, eta)`. Tests check that DDIM with η = 0 is deterministic, that with enough steps both samplers recover the data mean and standard deviation, and that DDIM with 50 steps is far more accurate than DDPM truncated to 50 steps.

## Exercises

1. Plot the standard-deviation error vs number of DDIM steps (5, 10, 20, 50, 100).
2. Interpolate between two starting noises with DDIM on the tiny DDPM from lesson 3.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-ddim-sampling
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DDIM (Oct 2020)
