"""img2img step arithmetic, LoRA for a diffusion U-Net, and ControlNet's zero convolution."""

from __future__ import annotations

from typing import Any

import torch
from torch import nn

TINY = "hf-internal-testing/tiny-stable-diffusion-torch"
ATTN_TARGETS = ("to_q", "to_k", "to_v", "to_out.0")


def img2img_schedule(timesteps: list[int], strength: float) -> list[int]:
    """Timesteps actually run by img2img (mirrors diffusers' get_timesteps)."""
    n = len(timesteps)
    init = min(int(n * strength), n)
    return timesteps[n - init :]


class LoRALinear(nn.Module):
    def __init__(self, base: nn.Linear, r: int = 4, alpha: float = 4.0) -> None:
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad_(False)
        self.down = nn.Linear(base.in_features, r, bias=False)
        self.up = nn.Linear(r, base.out_features, bias=False)
        nn.init.normal_(self.down.weight, std=1 / r)
        nn.init.zeros_(self.up.weight)
        self.scale = alpha / r

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.base(x) + self.scale * self.up(self.down(x))


def add_lora(model: nn.Module, r: int = 4) -> int:
    """Freeze the model, wrap attention projections with LoRA, return number of wrapped layers."""
    for p in model.parameters():
        p.requires_grad_(False)
    wrapped = 0
    for name, module in list(model.named_modules()):
        if not name.endswith(("attn1", "attn2")):
            continue
        for target in ATTN_TARGETS:
            parent_name, _, child = target.rpartition(".")
            holder = module.get_submodule(parent_name) if parent_name else module
            layer = holder._modules.get(child)
            if isinstance(layer, nn.Linear):
                holder._modules[child] = LoRALinear(layer, r=r)
                wrapped += 1
    return wrapped


def trainable_share(model: nn.Module) -> float:
    total = sum(p.numel() for p in model.parameters())
    train = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return train / total


class ZeroConv(nn.Conv2d):
    """1x1 convolution initialised to zero, as used to join ControlNet to the base U-Net."""

    def __init__(self, channels: int) -> None:
        super().__init__(channels, channels, kernel_size=1)
        nn.init.zeros_(self.weight)
        if self.bias is not None:
            nn.init.zeros_(self.bias)


def load_tiny_unet() -> Any:
    from diffusers import UNet2DConditionModel

    return UNet2DConditionModel.from_pretrained(TINY, subfolder="unet")


if __name__ == "__main__":
    print(img2img_schedule(list(range(999, -1, -20)), 0.6)[:5])
    unet = load_tiny_unet()
    print("wrapped", add_lora(unet), "trainable share", round(trainable_share(unet), 4))
