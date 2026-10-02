from threat_model import (
    OWASP_LLM_2025,
    PLATFORM,
    Flow,
    Threat,
    generate,
    platform_model,
    report,
    unmitigated,
)


def test_owasp_2025_list() -> None:
    assert len(OWASP_LLM_2025) == 10
    assert (
        OWASP_LLM_2025["LLM01"] == "Prompt Injection"
        and OWASP_LLM_2025["LLM10"] == "Unbounded Consumption"
    )


def test_generation_respects_trust_boundaries() -> None:
    threats = generate(PLATFORM)
    flows = {(t.flow.source, t.flow.target) for t in threats}
    assert ("api-gateway", "triage") not in flows  # internal hop, same trust zone
    prompt = [t for t in threats if t.flow.kind == "prompt"]
    assert {t.stride for t in prompt} == set("TIDE")
    assert next(t for t in prompt if t.stride == "T").owasp == ["LLM01"]


def test_scoring_and_report() -> None:
    t = Threat(Flow("a", "b", "x", True), "S", [], likelihood=3, impact=2)
    assert (t.risk, t.level) == (6, "high")
    threats = platform_model()
    assert unmitigated(threats) == []
    text = report(threats)
    assert text.splitlines()[2].split("|")[4].strip().startswith("9")
    assert (
        "LLM06 Excessive Agency" in text and "TODO" in text
    )  # medium risks still listed for follow-up
