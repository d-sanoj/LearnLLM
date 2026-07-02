import numpy as np
import torch

from ddpm import Schedule, TinyUNet, sample, time_embedding
from train_ddpm import train


def test_time_embedding_shape_and_distinct() -> None:
    e = time_embedding(torch.tensor([0, 1, 100]))
    assert e.shape == (3, 32)
    assert not torch.allclose(e[1], e[2])


def test_unet_preserves_shape() -> None:
    out = TinyUNet()(torch.randn(5, 1, 8, 8), torch.randint(0, 200, (5,)))
    assert out.shape == (5, 1, 8, 8)


def test_training_and_sampling() -> None:
    model, sched, history = train(steps=400)
    assert np.mean(history[-50:]) < 0.5
    a = sample(model, sched, 4, seed=3)
    b = sample(model, sched, 4, seed=3)
    torch.testing.assert_close(a, b)
    assert a.shape == (4, 1, 8, 8)
    assert a.min() >= -1 and a.max() <= 1
    assert 0.05 < a.std().item() < 1.0
    assert Schedule().alpha_bar[-1] < 0.01
