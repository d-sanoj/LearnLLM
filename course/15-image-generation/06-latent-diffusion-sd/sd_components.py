"""Inspect a tiny Stable Diffusion pipeline and denoise manually, step by step."""

from __future__ import annotations

from typing import Any

import torch

TINY = "hf-internal-testing/tiny-stable-diffusion-torch"


def load() -> Any:
    from diffusers import StableDiffusionPipeline

    return StableDiffusionPipeline.from_pretrained(TINY, safety_checker=None)


def params(module: torch.nn.Module) -> int:
    return sum(p.numel() for p in module.parameters())


def encode_prompt(pipe: Any, prompt: str) -> torch.Tensor:
    ids = pipe.tokenizer(
        prompt,
        padding="max_length",
        max_length=pipe.tokenizer.model_max_length,
        truncation=True,
        return_tensors="pt",
    ).input_ids
    with torch.no_grad():
        return pipe.text_encoder(ids)[0]


@torch.no_grad()
def manual_generate(
    pipe: Any, prompt: str, steps: int = 4, guidance: float = 7.5, size: int = 64, seed: int = 0
) -> torch.Tensor:
    cond, uncond = encode_prompt(pipe, prompt), encode_prompt(pipe, "")
    text = torch.cat([uncond, cond])
    shape = (
        1,
        pipe.unet.config.in_channels,
        size // pipe.vae_scale_factor,
        size // pipe.vae_scale_factor,
    )
    latents = (
        torch.randn(shape, generator=torch.Generator().manual_seed(seed))
        * pipe.scheduler.init_noise_sigma
    )
    pipe.scheduler.set_timesteps(steps)
    for t in pipe.scheduler.timesteps:
        inp = pipe.scheduler.scale_model_input(torch.cat([latents] * 2), t)
        eps_u, eps_c = pipe.unet(inp, t, encoder_hidden_states=text).sample.chunk(2)
        eps = eps_u + guidance * (eps_c - eps_u)
        latents = pipe.scheduler.step(eps, t, latents).prev_sample
    image = pipe.vae.decode(latents / pipe.vae.config.scaling_factor).sample
    return (image / 2 + 0.5).clamp(0, 1)


def describe(pipe: Any) -> dict[str, Any]:
    return {
        "vae": params(pipe.vae),
        "unet": params(pipe.unet),
        "text_encoder": params(pipe.text_encoder),
        "latent_channels": pipe.vae.config.latent_channels,
        "vae_scale_factor": pipe.vae_scale_factor,
        "scheduler": type(pipe.scheduler).__name__,
    }


if __name__ == "__main__":
    print(describe(load()))
