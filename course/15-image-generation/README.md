# 15 · Image Generation

Diffusion models explained, trained tiny on CPU, and used through diffusers with small or random-weight pipelines.

## Environment

`requirements.in` lists what the lessons import directly; `requirements.txt` is the full lock with `uv pip compile --exclude-newer 2026-06-30T16:43:48Z`, so every version is one that was published before the module's first lesson.

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt
pytest -q
```

## Lessons

| # | Lesson | Existed since |
|---|---|---|
| 01 | [Map of generative models](01-generative-models-map/) | GAN (Jun 2014), VAE (Dec 2013) |
| 02 | [Diffusion intuition](02-diffusion-intuition/) | DDPM (Jun 2020), Sohl-Dickstein (Mar 2015) |
| 03 | [Train a tiny DDPM on CPU](03-tiny-ddpm-train/) | DDPM (Jun 2020), U-Net (May 2015) |
| 04 | [Samplers: DDPM vs DDIM](04-ddim-sampling/) | DDIM (Oct 2020) |
| 05 | [Conditioning and guidance](05-classifier-free-guidance/) | Classifier-free guidance (Dec 2021 workshop, arXiv Jul 2022) |
| 06 | [Latent diffusion and Stable Diffusion](06-latent-diffusion-sd/) | CLIP (Jan 2021), Latent Diffusion (Dec 2021), Stable Diffusion release (Aug 22 2022) |
| 07 | [Diffusers pipelines](07-diffusers-pipelines/) | diffusers (May 2022), SD-Turbo (Nov 2023) |
| 08 | [Adapting image models](08-adapting-image-models/) | ControlNet (Feb 2023) |
| 09 | [Image generation as a service](09-image-gen-service/) | C2PA (2021) |
