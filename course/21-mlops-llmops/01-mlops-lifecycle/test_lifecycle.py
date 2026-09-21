import pytest

from lifecycle import PRACTICES, debt_smells, maturity


def test_levels() -> None:
    assert maturity(set()) == (
        0,
        [
            "artifacts_in_registry",
            "datasets_versioned",
            "eval_set_exists",
            "experiments_tracked",
            "prompts_versioned",
        ],
    )
    level1 = {p for p, lvl in PRACTICES.items() if lvl == 1}
    level, nxt = maturity(level1 | {"ci_runs_evals"})
    assert level == 1 and "ci_runs_evals" not in nxt and "quality_monitoring" in nxt
    assert maturity(set(PRACTICES)) == (2, [])
    with pytest.raises(KeyError):
        maturity({"vibes"})


def test_level2_practices_do_not_count_without_level1() -> None:
    level2 = {p for p, lvl in PRACTICES.items() if lvl == 2}
    assert maturity(level2)[0] == 0


def test_smells() -> None:
    project = {
        "prompts_location": "inline",
        "eval_gate": False,
        "model": "some-model-latest",
        "config_files": 3,
    }
    assert debt_smells(project) == [
        "prompts in code without version",
        "no evaluation gate before deploy",
        "unpinned model id",
    ]
    assert (
        debt_smells({"prompts_location": "registry", "eval_gate": True, "model": "m-2026-09-01"})
        == []
    )
