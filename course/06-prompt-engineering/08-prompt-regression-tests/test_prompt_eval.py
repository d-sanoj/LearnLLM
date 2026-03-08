import json

from prompt_eval import Report, evaluate, gate, normalise


def test_normalise():
    assert normalise("Hardware.") == "hardware"
    assert normalise("  Hardware request") == "hardware"
    assert normalise("") == ""
