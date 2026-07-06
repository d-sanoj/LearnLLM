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
