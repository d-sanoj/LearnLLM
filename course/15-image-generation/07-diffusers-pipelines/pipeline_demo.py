"""diffusers pipelines: schedulers, seeds, batches, and an opt-in SD-Turbo path."""

from __future__ import annotations

import os
from typing import Any

import numpy as np
import torch

TINY = "hf-internal-testing/tiny-stable-diffusion-torch"
TURBO = "stabilityai/sd-turbo"


def tiny_pipeline() -> Any:
    from diffusers import StableDiffusionPipeline

    return StableDiffusionPipeline.from_pretrained(TINY, safety_checker=None)


def use_scheduler(pipe: Any, name: str) -> Any:
    import diffusers

    cls = getattr(diffusers, name)
    pipe.scheduler = cls.from_config(pipe.scheduler.config)
    return pipe


def generate(pipe: Any, prompt: str, seed: int, steps: int = 4, n: int = 1) -> np.ndarray:
    out = pipe(
        prompt,
        num_inference_steps=steps,
        height=64,
        width=64,
        num_images_per_prompt=n,
        generator=torch.Generator().manual_seed(seed),
        output_type="np",
    )
    return np.asarray(out.images)
