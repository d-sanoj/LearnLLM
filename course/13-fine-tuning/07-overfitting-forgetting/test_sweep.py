import pytest

from sweep import Run, best_epoch, curve, grid, pretrained_on_a, probe_loss, select


@pytest.fixture(scope="module")
def base():  # type: ignore[no-untyped-def]
    return pretrained_on_a()


def test_long_training_overfits(base) -> None:  # type: ignore[no-untyped-def]
    runs = curve(base, lr=1e-2, epochs=3000, every=100)
    assert runs[-1].train_b < runs[0].train_b
    assert best_epoch(runs) < runs[-1].epochs
    assert runs[-1].val_b > min(r.val_b for r in runs)


def test_fine_tuning_on_b_forgets_a(base) -> None:  # type: ignore[no-untyped-def]
    runs = grid(base)
    before = probe_loss(base)
    low = [r.probe_a for r in runs if r.lr == 1e-4]
    high = [r.probe_a for r in runs if r.lr == 1e-2]
    assert max(high) > 5 * before
    assert sum(high) / len(high) > sum(low) / len(low)


def test_selection_respects_forgetting_budget() -> None:
    runs = [
        Run(1e-3, 100, 0.1, 0.30, 0.05),
        Run(1e-2, 100, 0.01, 0.10, 0.50),
        Run(1e-2, 50, 0.05, 0.2, 0.2),
    ]
    chosen = select(runs, max_probe_a=0.25)
    assert chosen is not None and chosen.val_b == 0.2
    assert select(runs, max_probe_a=0.01) is None
