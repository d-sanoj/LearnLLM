import string
from pathlib import Path

from audit_deps import check_requirements, pip_audit_command, run_bandit, summarise_pip_audit
from scan_secrets import entropy, scan_paths, scan_text

# Fake credentials are assembled at runtime so this file never contains a secret-shaped literal.
FAKE_GH = "ghp_" + "a1" * 18
FAKE_AWS = "AKIA" + "Q" * 16
FAKE_RANDOM = string.ascii_letters[:30]


def test_secret_rules() -> None:
    text = "\n".join(
        [
            f'token = "{FAKE_GH}"',
            f'aws = "{FAKE_AWS}"',
            'password = "' + "hunter2" * 2 + '"',
            'api_key = "sk-example-placeholder-key-not-real-000000"',
            f'blob = "{FAKE_RANDOM}"',
            'name = "' + "a" * 28 + '"',
        ]
    )
    rules = {f.line: f.rule for f in scan_text(text)}
    assert rules == {
        1: "github_token",
        2: "aws_access_key",
        3: "password_assignment",
        5: "high_entropy_string",
    }
    assert entropy("aaaa") == 0


def test_scan_paths(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text(f"KEY = '{FAKE_AWS}'\n")
    (tmp_path / ".env").write_text("LLM_API_KEY=" + "sk-" + "Ab3" * 12 + "\n")
    (tmp_path / "ok.py").write_text("print('hello')\n")
    assert {f.path for f in scan_paths(tmp_path)} == {"app.py", ".env"}


def test_requirements_policy() -> None:
    text = "fastapi==0.142.2\npydantic>=2\nrequests\n# comment\n"
    assert check_requirements(text) == [
        "pydantic: not pinned with ==",
        "requests: not pinned with ==",
    ]
    hashed = "fastapi==0.142.2 \\\n    --hash=sha256:abc\nuvicorn==0.53.0\n"
    assert check_requirements(hashed, require_hashes=True) == ["uvicorn: missing --hash"]


def test_pip_audit_summary_and_command() -> None:
    report = {
        "dependencies": [
            {
                "name": "jinja2",
                "version": "3.1.2",
                "vulns": [{"id": "GHSA-h5c8-rqwp-cp95", "fix_versions": ["3.1.3"]}],
            },
            {"name": "fastapi", "version": "0.142.2", "vulns": []},
        ]
    }
    assert summarise_pip_audit(report) == [
        {"package": "jinja2", "version": "3.1.2", "id": "GHSA-h5c8-rqwp-cp95", "fix": "3.1.3"}
    ]
    assert pip_audit_command(Path("requirements.txt"))[2:4] == ["pip_audit", "-r"]


def test_bandit_flags_risky_code(tmp_path: Path) -> None:
    (tmp_path / "risky.py").write_text(
        "import subprocess\nimport yaml\n\n"
        "def run(cmd, doc):\n    subprocess.run(cmd, shell=True)\n    return eval(doc), yaml.load(doc)\n"
    )
    ids = {r["test_id"] for r in run_bandit(tmp_path)}
    assert {"B602", "B307", "B506"} <= ids
