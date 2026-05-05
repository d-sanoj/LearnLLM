import json

from reflect import FakeModel, Outcome, fix_rate, guarded, json_checker, pii_checker

CHECKS = [json_checker({"name", "team"}), pii_checker]
DRAFTS = {
    "good": '{"name": "Ana", "team": "Payments"}',
    "missing": '{"name": "Ana"}',
    "leaky": '{"name": "Ana", "team": "Payments", "contact": "ana@example.com"}',
    "truncated": '{"name": "Ana", "team": "Payments"',
}


def test_valid_output_untouched() -> None:
    model = FakeModel(DRAFTS)
    out = guarded("good", model, CHECKS)
    assert out.passed and out.rounds == 0 and model.calls == 1


def test_repairs() -> None:
    model = FakeModel(DRAFTS)
    missing = guarded("missing", model, CHECKS)
    assert missing.passed and json.loads(missing.text)["team"] == "unknown"
    leaky = guarded("leaky", model, CHECKS)
    assert leaky.passed and "example.com" not in leaky.text
    truncated = guarded("truncated", model, CHECKS)
    assert truncated.passed and truncated.first_errors == ["output is not valid JSON"]


def test_round_cap() -> None:
    class Stubborn(FakeModel):
        def revise(self, text: str, errors: list[str]) -> str:
            self.calls += 1
            return text

    out = guarded("missing", Stubborn(DRAFTS), CHECKS, max_rounds=2)
    assert not out.passed and out.rounds == 2


def test_fix_rate() -> None:
    outs = [
        Outcome("", True, 0, []),
        Outcome("", True, 1, ["e"]),
        Outcome("", False, 2, ["e"]),
    ]
    assert fix_rate(outs) == 0.5
    assert fix_rate([]) == 1.0
