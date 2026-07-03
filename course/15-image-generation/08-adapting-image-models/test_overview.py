import pytest
import torch
from torch import nn

from controlnet_lora_overview import (
    TINY,
    LoRALinear,
    ZeroConv,
    add_lora,
    img2img_schedule,
    trainable_share,
)


def test_img2img_schedule() -> None:
    ts = list(range(999, -1, -20))  # 50 steps
    assert len(img2img_schedule(ts, 0.6)) == 30
    assert img2img_schedule(ts, 1.0) == ts
    assert img2img_schedule(ts, 0.0) == []
    assert img2img_schedule(ts, 0.3)[0] < img2img_schedule(ts, 0.8)[0]


def test_lora_linear_starts_as_identity_update() -> None:
    torch.manual_seed(0)
    base = nn.Linear(16, 8)
    lora = LoRALinear(base, r=2)
    x = torch.randn(3, 16)
    torch.testing.assert_close(lora(x), base(x))
    assert not base.weight.requires_grad and lora.up.weight.requires_grad


def test_zero_conv_is_noop_at_init() -> None:
    zc = ZeroConv(4)
    out = zc(torch.randn(1, 4, 8, 8))
    assert torch.count_nonzero(out) == 0
    out.sum().backward()
    assert zc.weight.grad is not None


def cached() -> bool:
    from huggingface_hub import try_to_load_from_cache

    return isinstance(try_to_load_from_cache(TINY, "unet/config.json"), str)


@pytest.mark.skipif(not cached(), reason="tiny SD pipeline not in local HF cache")
def test_lora_on_tiny_unet() -> None:
    from controlnet_lora_overview import load_tiny_unet

    unet = load_tiny_unet()
    torch.manual_seed(0)
    lat = torch.randn(1, 4, 32, 32)
    text = torch.randn(1, 77, unet.config.cross_attention_dim)
    with torch.no_grad():
        before = unet(lat, 10, encoder_hidden_states=text).sample
    assert add_lora(unet) > 0
    with torch.no_grad():
        after = unet(lat, 10, encoder_hidden_states=text).sample
    torch.testing.assert_close(before, after)
    assert 0 < trainable_share(unet) < 0.2
