# Diffusion intuition

Module 15 · Image Generation · lesson 2 of 9

**Goal.** Forward noising, noise schedules and closed-form q(x_t given x_0) on images.

## Destroying data, gently

Diffusion models (DDPM, Ho, Jain and Abbeel, June 2020) are built on a fixed **forward process** that adds Gaussian noise over `T` steps:

`q(x_t given x_{t-1}) = N( sqrt(1 − β_t) · x_{t-1}, β_t · I )`

with a **noise schedule** `β_1 … β_T` (linear from 1e-4 to 0.02 in DDPM; the **cosine** schedule of Nichol and Dhariwal, 2021, destroys information more evenly). Defining `α_t = 1 − β_t` and `ᾱ_t = Π α_s`, any step can be sampled **in closed form**:

`x_t = sqrt(ᾱ_t) · x_0 + sqrt(1 − ᾱ_t) · ε`, with `ε ~ N(0, I)`.

This is what makes training cheap: pick a random `t`, noise `x_0` in one shot, and train a network to predict `ε` (next lesson). The **signal-to-noise ratio** `SNR(t) = ᾱ_t / (1 − ᾱ_t)` falls monotonically; at `t = T` the image is essentially pure noise, so generation can start from `N(0, I)`.

## Code

`forward_process.py` implements linear and cosine schedules, `q_sample` (closed form) and `q_step` (one step), and an SNR helper, applied to 8×8 digit images from scikit-learn. Tests check that the closed form matches running the steps one by one in distribution (mean and variance), that `ᾱ` decreases to near zero, that SNR is monotonic, and that the cosine schedule keeps more signal mid-way than the linear one.

## Exercises

1. Plot a digit at t = 0, 50, 100, 200, 500, 1000 for both schedules.
2. Find the step at which SNR drops below 1 for each schedule.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-diffusion-intuition
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- DDPM (Jun 2020), Sohl-Dickstein (Mar 2015)
