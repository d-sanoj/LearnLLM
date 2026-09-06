import importlib.util

import numpy as np
import pytest

from semantic_cache import BagOfWords, SemanticCache

SCOPE_A = ("tenant-a", "model-v1", "prompt-v3")
SCOPE_B = ("tenant-b", "model-v1", "prompt-v3")


@pytest.fixture
def cache() -> SemanticCache:
    c = SemanticCache(embed=BagOfWords(), threshold=0.9)
    c.store("How do I reset my password?", "Use Settings > Security > Reset.", SCOPE_A)
    return c


def test_paraphrase_hits_and_near_miss_misses(cache: SemanticCache) -> None:
    hit = cache.lookup("how can I reset the password", SCOPE_A)
    assert hit is not None and hit[0].startswith("Use Settings")
    assert cache.lookup("How do I reset my 2FA device?", SCOPE_A) is None


def test_tenant_isolation_and_invalidation(cache: SemanticCache) -> None:
    assert cache.lookup("How do I reset my password?", SCOPE_B) is None
    cache.invalidate(SCOPE_A)
    assert cache.lookup("How do I reset my password?", SCOPE_A) is None


def test_ttl_and_no_cache_rules() -> None:
    now = [0.0]
    c = SemanticCache(embed=BagOfWords(), ttl=60, clock=lambda: now[0])
    assert c.store("refund policy", "30 days", SCOPE_A)
    assert not c.store("what is my balance today", "$12", SCOPE_A)
    assert not c.store("refund status", "sent", SCOPE_A, used_tools=True)
    now[0] = 61
    assert c.lookup("refund policy", SCOPE_A) is None
    assert c.lookup("what is my order status now", SCOPE_A) is None
    assert c.stats == {"hits": 0, "misses": 1, "skipped": 1}


def minilm_available() -> bool:
    if importlib.util.find_spec("sentence_transformers") is None:
        return False
    from huggingface_hub import try_to_load_from_cache

    return isinstance(
        try_to_load_from_cache("sentence-transformers/all-MiniLM-L6-v2", "config.json"), str
    )


@pytest.mark.skipif(
    not minilm_available(), reason="sentence-transformers or MiniLM not available locally"
)
def test_with_real_embeddings() -> None:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    c = SemanticCache(embed=lambda t: np.asarray(model.encode(t), dtype=np.float64), threshold=0.85)
    c.store("How do I reset my password?", "answer", SCOPE_A)
    assert c.lookup("I forgot my password, how can I change it?", SCOPE_A) is not None
