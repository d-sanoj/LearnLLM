import os
import subprocess
import sys
from pathlib import Path

import pytest

from notifier import DeliveryError, Notifier

HERE = Path(__file__).parent


class FakeChannel:
    """A fake: works like a channel, but lets a test choose how many sends fail."""

    def __init__(self, name: str, failures: int = 0) -> None:
        self.name = name
        self.failures = failures
        self.sent: list[tuple[str, str]] = []

    def send(self, recipient: str, message: str) -> None:
        if self.failures > 0:
            self.failures -= 1
            raise DeliveryError(self.name)
        self.sent.append((recipient, message))


def test_primary_success():
    primary = FakeChannel("email")
    assert Notifier(primary).notify("ada", "hello") == "email"
    assert primary.sent == [("ada", "hello")]


def test_retry_then_success_on_primary():
    primary = FakeChannel("email", failures=1)
    assert Notifier(primary, attempts=2).notify("ada", "hi") == "email"


def test_fallback_after_primary_exhausted():
    primary, backup = FakeChannel("email", failures=5), FakeChannel("sms")
    assert Notifier(primary, backup, attempts=2).notify("ada", "hi") == "sms"
    assert backup.sent == [("ada", "hi")]


def test_error_when_no_fallback():
    with pytest.raises(DeliveryError, match="email failed after 2"):
        Notifier(FakeChannel("email", failures=9)).notify("ada", "hi")


def test_validation():
    with pytest.raises(ValueError):
        Notifier(FakeChannel("x"), attempts=0)
    with pytest.raises(ValueError, match="empty"):
        Notifier(FakeChannel("x")).notify("ada", "  ")


@pytest.mark.skipif(os.environ.get("INNER_COVERAGE_RUN") == "1", reason="avoid recursion")
def test_module_has_full_branch_coverage(tmp_path):
    env = {**os.environ, "INNER_COVERAGE_RUN": "1", "COVERAGE_FILE": str(tmp_path / ".cov")}
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "--cov=notifier",
            "--cov-branch",
            "--cov-fail-under=100",
            "test_notifier.py",
        ],
        cwd=HERE,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout[-800:]
