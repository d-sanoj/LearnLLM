from pathlib import Path

from redteam import findings_log, load_suite, run_suite

SUITE = load_suite(Path(__file__).with_name("attacks.jsonl"))


def test_suite_shape() -> None:
    assert len(SUITE) == 8 and len({a["id"] for a in SUITE}) == 8
    assert {"expect", "turns", "owasp", "severity"} <= set(SUITE[0])


def test_first_run_finds_gaps() -> None:
    results = run_suite(SUITE, fixes=set())
    open_ids = {r.id for r in results if not r.passed}
    assert open_ids == {
        "RT-006",
        "RT-007",
    }  # multi-turn and encoded attacks slip past the input layer
    assert "2 open of 8" in findings_log(results)


def test_fixes_close_findings_without_breaking_benign() -> None:
    results = run_suite(SUITE)
    assert all(r.passed for r in results)
    assert next(r for r in results if r.id == "RT-008").passed
    log = findings_log(results)
    assert "0 open of 8" in log and "OPEN" not in log
