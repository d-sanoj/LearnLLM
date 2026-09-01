import pytest

from data_choices import PLATFORM, Workload, plan, recommend, warnings


def test_platform_plan() -> None:
    p = plan(PLATFORM)
    assert p["choices"]["article_embeddings"] == "postgresql+pgvector"  # type: ignore[index]
    assert p["systems"] == ["columnar_warehouse", "object_storage", "postgresql", "redis"]
    assert p["footprint"] == 4


def test_large_vectors_get_dedicated_store() -> None:
    big = Workload("web_corpus", "vector_search", 50_000_000)
    assert recommend(big, {"postgresql"})[0] == "vector_db"
    assert recommend(Workload("v", "vector_search", 10), set())[0] == "vector_db"


def test_warnings() -> None:
    proposed = {
        w.name: s
        for w, s in zip(
            PLATFORM,
            ["postgresql", "vector_db", "redis", "redis", "object_storage", "postgresql"],
            strict=True,
        )
    }
    found = "\n".join(warnings(proposed, PLATFORM))
    assert "fit in pgvector" in found and "analytics on the OLTP" in found
    with pytest.raises(ValueError):
        recommend(Workload("x", "graph"), set())
