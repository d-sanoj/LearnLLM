import math
from pathlib import Path

import pytest
import torch

from dpo_demo import dpo_loss, dry_run_config, train


def test_loss_is_log2_when_policy_equals_reference() -> None:
    x = torch.tensor([-3.0, -5.0])
    loss, margin = dpo_loss(x, x - 1, x, x - 1)
    assert loss.item() == pytest.approx(math.log(2))
    assert torch.all(margin == 0)


def test_loss_by_hand() -> None:
    loss, margin = dpo_loss(
        torch.tensor([-1.0]),
        torch.tensor([-4.0]),
        torch.tensor([-2.0]),
        torch.tensor([-3.0]),
        beta=0.5,
    )
    # margin = 0.5 * ((-1 + 2) - (-4 + 3)) = 1.0
    assert margin.item() == pytest.approx(1.0)
    assert loss.item() == pytest.approx(-math.log(1 / (1 + math.exp(-1.0))))


def test_training_learns_preferences() -> None:
    losses, acc_before, acc_after = train(steps=50)
    assert losses[-1] < losses[0]
    assert acc_before == 0.0
    assert acc_after == 1.0


def test_dry_run_config(tmp_path: Path) -> None:
    cfg = dry_run_config(str(tmp_path))
    assert cfg.beta == 0.1
    assert list(cfg.loss_type) == ["sigmoid"]
    assert cfg.max_length == 512
