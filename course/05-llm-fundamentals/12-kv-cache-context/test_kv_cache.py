import torch

from kv_cache import KVCache, OneLayerAttention, cache_bytes


def test_cached_decoding_equals_full_recompute():
    torch.manual_seed(0)
    layer = OneLayerAttention(16).eval()
    x = torch.randn(12, 16)
    with torch.no_grad():
        full = layer.forward_full(x)
        cache = KVCache()
        stepped = torch.stack([layer.forward_step(x[t], cache) for t in range(len(x))])
    assert torch.allclose(full, stepped, atol=1e-5)
    assert len(cache) == 12


def test_cache_grows_one_entry_per_step():
    layer = OneLayerAttention(4)
    cache = KVCache()
    with torch.no_grad():
        for t in range(3):
            layer.forward_step(torch.randn(4), cache)
            assert len(cache) == t + 1


def test_cache_memory_formula():
    # A 7B-class model: 32 layers, 32 KV heads of size 128, fp16, 4096 tokens -> 2 GiB.
    assert cache_bytes(32, 32, 128, 4096) == 2 * 1024**3
    # Grouped-query attention with 8 KV heads uses a quarter of that.
    assert cache_bytes(32, 8, 128, 4096) == cache_bytes(32, 32, 128, 4096) // 4
