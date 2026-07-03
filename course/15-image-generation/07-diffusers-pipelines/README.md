# Diffusers pipelines

Module 15 · Image Generation · lesson 7 of 9

**Goal.** Pipelines, schedulers and seeds; tiny pipeline offline; optional SD-Turbo run on CPU.

## The diffusers toolbox

Hugging Face **diffusers** packages models, schedulers and pipelines:

- `DiffusionPipeline.from_pretrained(repo)` loads every component listed in `model_index.json`.
- **Schedulers** are interchangeable: `pipe.scheduler = DDIMScheduler.from_config(pipe.scheduler.config)`.
- **Seeds**: pass `generator=torch.Generator().manual_seed(n)` for reproducible images (same library versions, same device).
- Key arguments: `num_inference_steps`, `guidance_scale`, `negative_prompt`, `height`/`width` (multiples of 8 × the VAE factor), `num_images_per_prompt`.
- Memory helpers (`enable_attention_slicing`, CPU offload) matter on small GPUs.

**Distilled few-step models.** **SD-Turbo** and SDXL-Turbo (Stability AI, November 2023) use adversarial diffusion distillation to generate in 1–4 steps without guidance, which makes CPU generation feasible (slowly). Their weights are gigabytes and come with a non-commercial research licence, so this lesson offers an **optional** script path for them and never downloads them in tests.

## Code

`pipeline_demo.py` builds the tiny test pipeline offline, swaps schedulers, demonstrates seed reproducibility and batch generation, and exposes `optional_sd_turbo(prompt)` that runs `stabilityai/sd-turbo` with 1 step and `guidance_scale=0.0` only when explicitly called with `RUN_SD_TURBO=1`. Tests cover scheduler swapping, reproducibility, different seeds giving different images and the guard on the optional path.

## Exercises

1. Time the tiny pipeline at 4, 8 and 16 steps with two different schedulers.
2. If you accept the licence, run the optional SD-Turbo path and save the image.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 07-diffusers-pipelines
python pipeline_demo.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- diffusers (May 2022), SD-Turbo (Nov 2023)
- Care: SD-Turbo weights are large and licence-restricted: optional, never in tests.
