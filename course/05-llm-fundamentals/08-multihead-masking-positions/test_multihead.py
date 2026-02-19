import pytest
import torch

from multihead import MultiHeadAttention, apply_rope, causal_mask, sinusoidal_positions


def test_causal_mask_shape():
    m = causal_mask(3)
    assert m.tolist() == [[True, False, False], [True, True, False], [True, True, True]]


def test_future_tokens_do_not_change_past_outputs():
    torch.manual_seed(0)
    mha = MultiHeadAttention(16, 4).eval()
    x = torch.randn(1, 6, 16)
    y = x.clone()
    y[:, 4:] = torch.randn(1, 2, 16)
    with torch.no_grad():
        a, b = mha(x), mha(y)
    assert torch.allclose(a[:, :4], b[:, :4], atol=1e-6)
    assert not torch.allclose(a[:, 4:], b[:, 4:])


def test_head_divisibility_and_param_count():
    with pytest.raises(ValueError):
        MultiHeadAttention(10, 3)
    mha = MultiHeadAttention(512, 8)
    expected = (512 * 1536 + 1536) + (512 * 512 + 512)
    assert sum(p.numel() for p in mha.parameters()) == expected


def test_sinusoidal_values():
    pe = sinusoidal_positions(10, 8)
    assert pe.shape == (10, 8)
    assert torch.allclose(pe[0, 0::2], torch.zeros(4)) and torch.allclose(
        pe[0, 1::2], torch.ones(4)
    )


def test_rope_preserves_norm_and_encodes_relative_position():
    torch.manual_seed(0)
    q, k = torch.randn(8), torch.randn(8)
    seq_q = apply_rope(q.repeat(10, 1))
    seq_k = apply_rope(k.repeat(10, 1))
    assert torch.allclose(seq_q.norm(dim=-1), q.norm().repeat(10), atol=1e-5)
    # Same offset (3) at different absolute positions gives the same score.
    assert torch.allclose(seq_q[5] @ seq_k[2], seq_q[7] @ seq_k[4], atol=1e-5)
    assert not torch.allclose(seq_q[5] @ seq_k[2], seq_q[5] @ seq_k[4], atol=1e-3)
