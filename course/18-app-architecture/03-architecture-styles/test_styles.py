from styles import FIT, SCENARIOS, STYLES, Context, rank, recommend


def test_fit_table_complete() -> None:
    assert all(set(row) == set(STYLES) for row in FIT.values())


def test_recommendations() -> None:
    assert recommend(SCENARIOS["internal-tool"]) in {"layered", "modular_monolith"}
    assert recommend(SCENARIOS["ai-support-platform"]) == "microservices"
    assert recommend(SCENARIOS["webhook-processor"]) == "serverless"


def test_disqualifiers_sink_styles() -> None:
    rows = rank(SCENARIOS["ai-support-platform"])
    assert rows[-1][0] == "serverless" and "GPU" in (rows[-1][2] or "")
    fast = Context({"spiky_load": 3}, strict_latency_ms=100)
    assert recommend(fast) != "serverless"
