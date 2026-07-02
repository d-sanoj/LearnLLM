# Latent diffusion and Stable Diffusion

Module 15 · Image Generation · lesson 6 of 9

**Goal.** VAE, U-Net and text encoder roles; inspect a tiny random-weight SD pipeline.

## Diffusion in a compressed space

Running diffusion on 512×512×3 pixels is expensive. **Latent diffusion** (Rombach et al., the paper behind Stable Diffusion, publicly released 22 August 2022) splits the job:

| Component | Role | In Stable Diffusion 1.x |
|---|---|---|
| **VAE** (`AutoencoderKL`) | Compress images to latents and back | 512×512×3 ↔ 64×64×4 (factor 8 per side) |
| **Text encoder** | Turn the prompt into a sequence of embeddings | CLIP ViT-L/14 text model, 77 tokens × 768 |
| **U-Net** (`UNet2DConditionModel`) | Predict noise in latent space, conditioned on text through **cross-attention** | ~860M parameters |
| **Scheduler** | The sampling algorithm (DDPM, DDIM, Euler, …) | Swappable without retraining |

Generation: encode the prompt (and an empty prompt for CFG) → start from random latents → denoise for N steps with guidance → decode latents with the VAE → image. Latents are scaled by a constant (`vae.config.scaling_factor`, 0.18215 for SD 1.x) to keep their variance near 1.

## Code

`sd_components.py` loads `hf-internal-testing/tiny-stable-diffusion-torch`, a randomly initialised **tiny** Stable Diffusion used for testing (it produces noise-like images but has the real architecture), and inspects each component: parameter counts, latent shapes from the VAE, text-embedding shapes and a manual denoising loop written out step by step. Tests check shapes, the VAE round trip, and that the manual loop matches the pipeline's output for the same seed.

## Exercises

1. Compute the latent shape and memory for a 1024×1024 image with an 8× VAE.
2. Replace the scheduler with `EulerDiscreteScheduler` in the manual loop.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 06-latent-diffusion-sd
python sd_components.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- CLIP (Jan 2021), Latent Diffusion (Dec 2021), Stable Diffusion release (Aug 22 2022)
- Care: Smoke test: tiny SD pipeline, 4 steps in about 3 s on CPU.
