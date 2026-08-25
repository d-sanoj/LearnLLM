import copy

from check_workflow import WORKFLOW, check, load

DOC = load()


def test_workflow_exists_and_is_valid() -> None:
    assert WORKFLOW.exists()
    assert check(DOC) == []
    assert set(DOC["on"]) == {"push", "pull_request", "workflow_dispatch"}


def test_broken_copies() -> None:
    bad = copy.deepcopy(DOC)
    del bad["on"]["push"]["paths"]
    bad["permissions"] = "write-all"
    del bad["jobs"]["lint"]["timeout-minutes"]
    bad["jobs"]["lint"]["steps"][0]["uses"] = "actions/checkout@main"
    bad["jobs"]["test"]["steps"][-1]["run"] = "python scripts/missing.py"
    bad["jobs"]["test"]["strategy"]["matrix"] = {"module": ["00-orientation"]}
    del bad["concurrency"]
    errors = "\n".join(check(bad))
    for expected in (
        "push: add path filters",
        "read-only",
        "lint: missing timeout",
        "pin actions/checkout@main",
        "scripts/missing.py does not exist",
        "changed-modules job",
        "concurrency",
    ):
        assert expected in errors
