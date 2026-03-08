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
