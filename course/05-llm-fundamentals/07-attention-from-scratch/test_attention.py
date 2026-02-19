import torch
import torch.nn.functional as F

from attention import scaled_dot_product_attention


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def test_shapes_and_row_sums():
    q, k, v = rand(2, 5, 8), rand(2, 7, 8, seed=1), rand(2, 7, 16, seed=2)
    out, w = scaled_dot_product_attention(q, k, v)
    assert out.shape == (2, 5, 16) and w.shape == (2, 5, 7)
    assert torch.allclose(w.sum(-1), torch.ones(2, 5))


def test_mask_gives_zero_weight():
    q, k, v = rand(1, 3, 4), rand(1, 3, 4, seed=1), rand(1, 3, 4, seed=2)
    mask = torch.tensor([[True, True, False]] * 3)
    _, w = scaled_dot_product_attention(q, k, v, mask)
    assert torch.all(w[..., 2] == 0)


def test_matches_pytorch_builtin():
    q, k, v = rand(2, 4, 6, 8), rand(2, 4, 6, 8, seed=1), rand(2, 4, 6, 8, seed=2)
    ours, _ = scaled_dot_product_attention(q, k, v)
    assert torch.allclose(ours, F.scaled_dot_product_attention(q, k, v), atol=1e-6)
    mask = torch.tril(torch.ones(6, 6, dtype=torch.bool))
    ours_m, _ = scaled_dot_product_attention(q, k, v, mask)
    assert torch.allclose(
        ours_m, F.scaled_dot_product_attention(q, k, v, attn_mask=mask), atol=1e-6
    )


def test_identical_keys_average_values():
    q = rand(1, 1, 4)
    k = torch.ones(1, 3, 4)
    v = torch.tensor([[[1.0], [2.0], [3.0]]])
    out, _ = scaled_dot_product_attention(q, k, v)
    assert torch.allclose(out, torch.tensor([[[2.0]]]))
