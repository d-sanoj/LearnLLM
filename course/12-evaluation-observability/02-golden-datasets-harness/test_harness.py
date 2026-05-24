from harness import load_cases, run


def test_cases_load() -> None:
    cases = load_cases()
    assert [c.id for c in cases] == ["refund-1", "refund-2", "ship-1", "ship-2", "acct-1"]


def test_report_and_slices() -> None:
    from harness import fake_system

    report = run(fake_system, load_cases())
    assert report.pass_rate == 0.8
    assert report.by_tag() == {"account": 0.0, "billing": 1.0, "shipping": 1.0}


def test_errors_are_failures_not_crashes() -> None:
    from harness import fake_system

    report = run(fake_system, load_cases())
    failed = [r for r in report.results if not r.passed]
    assert len(failed) == 1
    assert failed[0].error == "TimeoutError: upstream timeout"


def test_markdown() -> None:
    report = run(lambda q: "a|b", load_cases()[:1])
    md = report.markdown()
    assert "| refund-1 | no | a\\|b |" in md
    assert md.endswith("Pass rate: 0%")
