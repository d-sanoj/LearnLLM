import pytest
import torch
from torch import nn

from loop import accumulation_matches_big_batch, toy_data, train, warmup_cosine


def test_schedule_shape() -> None:
    f = warmup_cosine(warmup=10, total=100)
    assert f(0) == pytest.approx(0.1)
    assert f(9) == pytest.approx(1.0)
    assert f(10) == pytest.approx(1.0)
    assert f(55) == pytest.approx(0.5)
    assert f(100) == pytest.approx(0.0, abs=1e-9)
    assert warmup_cosine(0, 10, min_ratio=0.1)(10) == pytest.approx(0.1)


def test_accumulation_equals_big_batch() -> None:
    big, accumulated = accumulation_matches_big_batch()
    torch.testing.assert_close(big, accumulated, rtol=1e-5, atol=1e-6)


def test_clipping_limits_norm() -> None:
    model = nn.Linear(4, 1)
    (model(torch.full((2, 4), 1000.0)).sum()).backward()
    total = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    assert total > 1.0
    after = torch.cat([p.grad.flatten() for p in model.parameters() if p.grad is not None]).norm()
    assert after == pytest.approx(1.0, rel=1e-4)


@pytest.mark.parametrize("bf16", [False, True])
def test_training_reduces_loss(bf16: bool) -> None:
    torch.manual_seed(0)
    x, y = toy_data()
    losses = train(nn.Linear(8, 1), x, y, steps=150, bf16=bf16)
    assert sum(losses[-10:]) / 10 < 0.05 * sum(losses[:10]) / 10
