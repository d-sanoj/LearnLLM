import pytest

from sdlc_phases import PHASE_NAMES, PHASES, next_phase, validate_plan


def full_plan():
    return {p.name: list(p.required_artifacts) for p in PHASES}


def test_complete_plan_has_no_gaps():
    assert validate_plan(full_plan()) == {}


def test_missing_artifacts_reported_per_phase():
    plan = full_plan()
    plan["design"] = ["design document"]
    del plan["operate"]
    gaps = validate_plan(plan)
    assert gaps["design"] == ["architecture decision records"]
    assert gaps["operate"] == ["runbook", "dashboards"]


def test_case_insensitive_matching():
    plan = full_plan()
    plan["plan"] = ["CHARTER", "Risk Register"]
    assert "plan" not in validate_plan(plan)


def test_unknown_phase_rejected():
    with pytest.raises(ValueError):
        validate_plan({"party": []})


def test_next_phase_order():
    assert next_phase("plan") == "requirements"
    assert next_phase(PHASE_NAMES[-1]) is None
