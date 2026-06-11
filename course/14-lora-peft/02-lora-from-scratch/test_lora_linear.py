import torch
from torch import nn

from lora_linear import LoRALinear, fit_low_rank_target, trainable


def test_zero_initial_delta() -> None:
    torch.manual_seed(0)
    base = nn.Linear(16, 8)
    layer = LoRALinear(base, r=4)
    x = torch.randn(3, 16)
    torch.testing.assert_close(layer(x), base(x))


def test_only_adapter_trains() -> None:
    layer = LoRALinear(nn.Linear(64, 32), r=4)
    assert trainable(layer) == 4 * 64 + 32 * 4
    assert not layer.base.weight.requires_grad


def test_merge_matches_unmerged() -> None:
    torch.manual_seed(1)
    layer = LoRALinear(nn.Linear(16, 16), r=2, alpha=4)
    with torch.no_grad():
        layer.B.normal_()
    x = torch.randn(5, 16)
    torch.testing.assert_close(layer.merge()(x), layer(x), rtol=1e-5, atol=1e-5)


def test_low_rank_target_is_learnable() -> None:
    assert fit_low_rank_target(rank=4, r=4) < 1e-3
    assert fit_low_rank_target(rank=8, r=1) > fit_low_rank_target(rank=8, r=8)
