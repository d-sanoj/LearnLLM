import torch
from torch import nn

from transformer_block import GPT, Block, GPTConfig, LayerNorm, expected_params


def test_layernorm_matches_pytorch():
    torch.manual_seed(0)
    x = torch.randn(2, 5, 16)
    ours, ref = LayerNorm(16), nn.LayerNorm(16)
    assert torch.allclose(ours(x), ref(x), atol=1e-5)


def test_block_preserves_shape():
    cfg = GPTConfig(d_model=32, n_heads=4)
    assert Block(cfg)(torch.randn(3, 10, 32)).shape == (3, 10, 32)


def test_gpt_logits_shape_and_causality():
    torch.manual_seed(0)
    cfg = GPTConfig(vocab_size=50, context=16, d_model=32, n_heads=4, n_layers=2)
    model = GPT(cfg).eval()
    idx = torch.randint(0, 50, (1, 12))
    changed = idx.clone()
    changed[0, 8:] = (changed[0, 8:] + 1) % 50
    with torch.no_grad():
        a, b = model(idx), model(changed)
    assert a.shape == (1, 12, 50)
    assert torch.allclose(a[:, :8], b[:, :8], atol=1e-5)


def test_parameter_count_matches_formula_with_tied_weights():
    cfg = GPTConfig(vocab_size=1000, context=128, d_model=64, n_heads=4, n_layers=3)
    model = GPT(cfg)
    assert sum(p.numel() for p in model.parameters()) == expected_params(cfg)
    assert model.head.weight is model.tok.weight


def test_gpt2_small_formula():
    cfg = GPTConfig(vocab_size=50257, context=1024, d_model=768, n_heads=12, n_layers=12)
    assert expected_params(cfg) == 124_439_808


def test_context_limit():
    model = GPT(GPTConfig(context=8))
    try:
        model(torch.zeros(1, 9, dtype=torch.long))
    except ValueError:
        return
    raise AssertionError("expected ValueError")
