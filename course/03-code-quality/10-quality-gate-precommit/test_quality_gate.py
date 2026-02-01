import re
from pathlib import Path

import yaml

from quality_gate import STEPS, Step, run_gate

ROOT = Path(__file__).resolve().parents[3]


def test_all_steps_pass_in_order():
    seen = []
    ok, report = run_gate(STEPS, lambda cmd: seen.append(cmd[2] if len(cmd) > 2 else cmd[-1]) or 0)
    assert ok and len(report) == len(STEPS)
    assert report[0].startswith("PASS lint")


def test_stops_at_first_failure():
    steps = (Step("a", ("a",)), Step("b", ("b",)), Step("c", ("c",)))
    ran = []

    def runner(cmd):
        ran.append(cmd[0])
        return 1 if cmd[0] == "b" else 0

    ok, report = run_gate(steps, runner)
    assert not ok and ran == ["a", "b"]
    assert report == ["PASS a", "FAIL b"]


def test_precommit_config_pins_every_repo():
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    assert config["repos"]
    for repo in config["repos"]:
        assert re.fullmatch(r"v\d+\.\d+\.\d+", repo["rev"]), repo["repo"]
        assert repo["hooks"]


def test_precommit_includes_ruff_and_mypy():
    config = yaml.safe_load((ROOT / ".pre-commit-config.yaml").read_text())
    ids = {hook["id"] for repo in config["repos"] for hook in repo["hooks"]}
    assert {"ruff-check", "ruff-format", "mypy"} <= ids
