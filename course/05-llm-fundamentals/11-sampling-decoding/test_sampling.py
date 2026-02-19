import math
from collections import Counter

import pytest
import torch

from sampling import apply_temperature, greedy, sample, top_k_filter, top_p_filter

# Probabilities 0.5, 0.25, 0.15, 0.10
LOGITS = torch.log(torch.tensor([0.5, 0.25, 0.15, 0.10]))


def test_greedy():
    assert greedy(LOGITS) == 0


def test_temperature_changes_sharpness():
    sharp = torch.softmax(apply_temperature(LOGITS, 0.5), -1)
    flat = torch.softmax(apply_temperature(LOGITS, 2.0), -1)
    assert sharp[0] > 0.5 > flat[0]
    with pytest.raises(ValueError):
        apply_temperature(LOGITS, 0)


def test_top_k_keeps_k_tokens():
    kept = torch.isfinite(top_k_filter(LOGITS, 2))
    assert kept.tolist() == [True, True, False, False]
    assert torch.isfinite(top_k_filter(LOGITS, 10)).all()


@pytest.mark.parametrize(("p", "expected"), [(0.5, 1), (0.6, 2), (0.75, 2), (0.8, 3), (1.0, 4)])
def test_top_p_keeps_smallest_nucleus(p, expected):
    assert int(torch.isfinite(top_p_filter(LOGITS, p)).sum()) == expected


def test_top_p_preserves_original_order():
    shuffled = LOGITS[[2, 0, 3, 1]]
    kept = torch.isfinite(top_p_filter(shuffled, 0.6))
    assert kept.tolist() == [False, True, False, True]


def test_sampling_frequencies_and_reproducibility():
    g = torch.Generator().manual_seed(0)
    counts = Counter(sample(LOGITS, generator=g) for _ in range(4000))
    assert math.isclose(counts[0] / 4000, 0.5, abs_tol=0.04)
    g1, g2 = torch.Generator().manual_seed(5), torch.Generator().manual_seed(5)
    assert [sample(LOGITS, generator=g1) for _ in range(20)] == [
        sample(LOGITS, generator=g2) for _ in range(20)
    ]


def test_combined_filters_never_pick_removed_tokens():
    g = torch.Generator().manual_seed(1)
    picks = {sample(LOGITS, temperature=1.5, top_k=3, top_p=0.7, generator=g) for _ in range(500)}
    assert picks <= {0, 1}
