# Adapting image models

Module 15 · Image Generation · lesson 8 of 9

**Goal.** img2img, inpainting, ControlNet and LoRA for diffusion explained with small demos or dry runs.

## Beyond text-to-image

Once you have a diffusion model, several techniques adapt it without retraining from scratch:

| Technique | Idea | Introduced |
|---|---|---|
| **img2img** (SDEdit) | Noise an input image part-way (`strength`), then denoise with a new prompt | SDEdit, Aug 2021 |
| **Inpainting** | Regenerate only a masked region; the model sees the mask and the unmasked image | SD inpainting checkpoints, 2022 |
| **DreamBooth** / textual inversion | Teach a new subject or style from a few images | Aug 2022 |
| **LoRA for diffusion** | Low-rank updates to the U-Net attention projections; small files, swappable styles | Adopted for SD early 2023 |
| **ControlNet** | A trainable copy of the encoder, joined through zero-initialised convolutions, conditions on edges, depth or pose | Zhang et al., Feb 2023 |

Two numbers are worth computing by hand: how many denoising steps img2img actually runs (`int(steps × strength)`), and how small a LoRA is compared with the U-Net it modifies. `img2img_notes.md` walks through img2img and inpainting in more detail.

## Code

`controlnet_lora_overview.py` gives you small, runnable versions of the ideas:

- `img2img_schedule` returns which timesteps run for a given strength.
- `LoRALinear` wraps a linear layer with a zero-initialised low-rank update, and `add_lora` injects it into the attention projections of the tiny Stable Diffusion U-Net, then counts trainable parameters.
- `ZeroConv` shows why ControlNet starts as a no-op: at initialisation its output is exactly zero, so the base model's behaviour is unchanged until training moves it.

Tests check the strength arithmetic, that LoRA leaves outputs unchanged at initialisation and trains only a small share of parameters, and the zero-convolution property.

## Exercises

1. Train the LoRA-wrapped tiny U-Net for 20 steps on a fixed random target and confirm only LoRA weights change.
2. Run img2img with the tiny pipeline at strengths 0.3 and 0.8.

## Run it

```bash
cd course/15-image-generation
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 08-adapting-image-models
python controlnet_lora_overview.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- ControlNet (Feb 2023)
