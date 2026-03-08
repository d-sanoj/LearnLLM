import json

from prompt_eval import Report, evaluate, gate, normalise


def test_normalise():
    assert normalise("Hardware.") == "hardware"
    assert normalise("  Hardware request") == "hardware"
    assert normalise("") == ""


def test_scores_per_version():
    old, new = evaluate("1.0.0"), evaluate("1.1.0")
    assert old.accuracy == 0.8 and sorted(old.failures) == ["t7", "t9"]
    assert new.accuracy == 0.9 and new.failures == ["t9"]


def test_gate_accepts_improvement():
    ok, message = gate(evaluate("1.0.0"), evaluate("1.1.0"))
    assert ok and "80% -> 90%" in message


def test_gate_rejects_regression_and_must_pass_failures():
    base = Report("a", 0.9)
    assert not gate(base, Report("b", 0.8))[0]
    assert gate(base, Report("b", 0.85), tolerance=0.1)[0]
    ok, message = gate(base, Report("c", 0.95, must_pass_failures=["t1"]))
    assert not ok and "t1" in message


def test_breaking_must_pass_case_is_caught(tmp_path):
    recordings = tmp_path / "recordings"
    recordings.mkdir()
    rows = [
        {"id": f"t{i}", "output": o}
        for i, o in enumerate(
            [
                "billing",
                "hardware",
                "billing",
                "software",
                "hardware",
                "access",
                "other",
                "billing",
                "access",
                "software",
            ],
            1,
        )
    ]
    (recordings / "triage_9.9.9.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    from prompt_eval import HERE

    report = evaluate("9.9.9", HERE / "golden.jsonl", recordings)
    assert report.accuracy == 0.9 and report.must_pass_failures == ["t1"]
    assert not gate(evaluate("1.1.0"), report)[0]
