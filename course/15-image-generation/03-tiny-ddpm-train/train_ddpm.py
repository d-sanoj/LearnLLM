"""Train the tiny DDPM on scikit-learn's 8x8 digits and save a sample grid."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import torch

from ddpm import Schedule, TinyUNet, loss, sample


def digits_tensor() -> torch.Tensor:
    from sklearn.datasets import load_digits

    x = load_digits().images.astype(np.float32) / 8.0 - 1.0
    return torch.from_numpy(x)[:, None]


def train(
    steps: int = 2000, batch: int = 128, lr: float = 2e-3, seed: int = 0
) -> tuple[TinyUNet, Schedule, list[float]]:
    torch.manual_seed(seed)
    data, sched, model = digits_tensor(), Schedule(), TinyUNet()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    history = []
    for _ in range(steps):
        x0 = data[torch.randint(0, len(data), (batch,))]
        loss_value = loss(model, x0, sched)
        opt.zero_grad()
        loss_value.backward()
        opt.step()
        history.append(loss_value.item())
    return model, sched, history


def save_grid(images: torch.Tensor, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(4, 8, figsize=(8, 4))
    for ax, img in zip(axes.flat, images, strict=False):
        ax.imshow(img[0].numpy(), cmap="gray", vmin=-1, vmax=1)
        ax.axis("off")
    fig.savefig(path, dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    model, sched, history = train()
    print(f"loss: first100={np.mean(history[:100]):.3f} last100={np.mean(history[-100:]):.3f}")
    save_grid(sample(model, sched, 32), Path(__file__).with_name("samples.png"))
