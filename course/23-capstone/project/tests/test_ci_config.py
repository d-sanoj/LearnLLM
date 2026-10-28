from pathlib import Path
from typing import Any

import pytest
import yaml

HERE = Path(__file__).resolve()
ROOT = next(
    (p for p in HERE.parents if (p / ".github" / "workflows" / "capstone-ci.yml").exists()), None
)
pytestmark = pytest.mark.skipif(ROOT is None, reason="workflow lives at the repository root")


@pytest.fixture(scope="module")
def wf() -> dict[str, Any]:
    assert ROOT is not None
    raw: dict[Any, Any] = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "capstone-ci.yml").read_text()
    )
    return {str(k): v for k, v in raw.items()}  # YAML 1.1 reads the key `on` as True


def test_triggers_and_hygiene(wf: dict[str, Any]) -> None:
    triggers = wf["True"]
    for event in ("push", "pull_request"):
        assert "course/23-capstone/**" in triggers[event]["paths"]
    assert triggers["push"]["branches"] == ["main"]
    assert wf["permissions"] == {"contents": "read"}
    assert wf["concurrency"]["cancel-in-progress"] is True
    assert wf["defaults"]["run"]["working-directory"] == "course/23-capstone/project"


def test_jobs(wf: dict[str, Any]) -> None:
    jobs = wf["jobs"]
    assert set(jobs) == {"check", "evals", "image"}
    assert all("timeout-minutes" in j for j in jobs.values())
    assert jobs["evals"]["needs"] == "check" and set(jobs["image"]["needs"]) == {"check", "evals"}
    assert "refs/heads/main" in jobs["image"]["if"]
    runs = {name: " ".join(s.get("run", "") for s in j["steps"]) for name, j in jobs.items()}
    assert "make check" in runs["check"] and "evals/run_evals.py" in runs["evals"]
    assert "docker/Dockerfile" in runs["image"]
    uses = [s["uses"] for j in jobs.values() for s in j["steps"] if "uses" in s]
    assert all("@v" in u for u in uses)


def test_referenced_files_exist(wf: dict[str, Any]) -> None:
    assert ROOT is not None
    project = ROOT / wf["defaults"]["run"]["working-directory"]
    for rel in ("Makefile", "evals/run_evals.py", "docker/Dockerfile", "pyproject.toml"):
        assert (project / rel).exists(), rel
