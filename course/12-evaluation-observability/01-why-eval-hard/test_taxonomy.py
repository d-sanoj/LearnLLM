import pytest

from taxonomy import TAXONOMY, Task, noisy_accuracy, recommend_metrics, run_variance


def test_taxonomy_has_four_families() -> None:
    assert set(TAXONOMY) == {"reference_based", "reference_free", "judgement", "operational"}


def test_extraction_task() -> None:
    m = recommend_metrics(
        Task(has_reference=True, structured_output=True, uses_retrieval=False, open_ended=False)
    )
    assert "exact_match" in m and "format_valid" in m and "rubric_llm_judge" not in m


def test_rag_chat_task() -> None:
    m = recommend_metrics(
        Task(has_reference=False, structured_output=False, uses_retrieval=True, open_ended=True)
    )
    assert {"faithfulness", "recall_at_k", "rubric_llm_judge", "latency_p95"} <= set(m)


def test_single_run_is_an_anecdote() -> None:
    v = run_variance(noisy_accuracy, n_runs=10)
    assert v.stdev > 0
    assert min(v.runs) != max(v.runs)
    assert v.mean == pytest.approx(0.8, abs=0.06)
