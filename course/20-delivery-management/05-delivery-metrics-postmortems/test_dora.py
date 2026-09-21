import datetime as dt
import os
import subprocess
from pathlib import Path

import pytest

from dora import Deployment, Incident, commit_times, report

UTC = dt.UTC
T0 = dt.datetime(2026, 9, 1, 9, 0, tzinfo=UTC)


def make_repo(path: Path, hours: list[float]) -> list[str]:
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    shas = []
    for i, h in enumerate(hours):
        when = (T0 + dt.timedelta(hours=h)).isoformat()
        env = {
            **os.environ,
            "GIT_AUTHOR_DATE": when,
            "GIT_COMMITTER_DATE": when,
            "GIT_AUTHOR_NAME": "t",
            "GIT_AUTHOR_EMAIL": "t@example.test",
            "GIT_COMMITTER_NAME": "t",
            "GIT_COMMITTER_EMAIL": "t@example.test",
        }
        (path / f"f{i}.txt").write_text(str(i))
        subprocess.run(["git", "add", "."], cwd=path, check=True, env=env)
        subprocess.run(["git", "commit", "-q", "-m", f"c{i}"], cwd=path, check=True, env=env)
        shas.append(
            subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True, check=True
            ).stdout.strip()
        )
    return shas


def test_dora_from_git(tmp_path: Path) -> None:
    shas = make_repo(tmp_path, [0, 1, 24, 25, 48])
    commits = commit_times(tmp_path)
    assert commits[shas[0]] == T0
    deploys = [
        Deployment(T0 + dt.timedelta(hours=2), (shas[0], shas[1])),  # lead times 2 h, 1 h
        Deployment(T0 + dt.timedelta(hours=27), (shas[2], shas[3]), failed=True),  # 3 h, 2 h
        Deployment(T0 + dt.timedelta(hours=50), (shas[4],)),  # 2 h
    ]
    incidents = [Incident(T0 + dt.timedelta(hours=27), T0 + dt.timedelta(hours=27, minutes=45))]
    r = report(deploys, incidents, commits, days=3)
    assert r == {
        "deploys_per_day": 1.0,
        "lead_time_h": 2.0,
        "change_failure_rate": pytest.approx(0.333),
        "time_to_restore_h": 0.75,
    }


def test_template_sections() -> None:
    text = (Path(__file__).parent / "postmortem_template.md").read_text()
    for section in (
        "## Timeline",
        "## Contributing factors",
        "## Action items",
        "## Runbook update",
    ):
        assert section in text
    assert "human error" in text  # warns against it
