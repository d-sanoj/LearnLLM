from pathlib import Path
from typing import Any

import pytest

from sandbox import SafeExecutor, ToolDenied, make_tools


@pytest.fixture
def env(tmp_path: Path) -> tuple[Path, list[str]]:
    (tmp_path / "notes.txt").write_text("hello")
    return tmp_path, []


def executor(env: tuple[Path, list[str]], allowed: set[str], approve: bool = False) -> SafeExecutor:
    base, outbox = env
    approvals: list[tuple[str, dict[str, Any]]] = []

    def approver(name: str, args: dict[str, Any]) -> bool:
        approvals.append((name, args))
        return approve

    return SafeExecutor(make_tools(base, outbox), allowed, approver)


def test_allow_list(env: tuple[Path, list[str]]) -> None:
    ex = executor(env, {"read_file"})
    assert ex.call("read_file", {"path": "notes.txt"}) == "hello"
    with pytest.raises(ToolDenied):
        ex.call("send_email", {"to": "a@b.c", "body": "hi"})


def test_path_traversal_blocked(env: tuple[Path, list[str]]) -> None:
    ex = executor(env, {"read_file"})
    with pytest.raises(ToolDenied, match="escapes"):
        ex.call("read_file", {"path": "../../etc/passwd"})


def test_side_effects_need_approval(env: tuple[Path, list[str]]) -> None:
    _, outbox = env
    with pytest.raises(ToolDenied, match="approval"):
        executor(env, {"send_email"}, approve=False).call("send_email", {"to": "x", "body": "b"})
    assert outbox == []
    assert (
        executor(env, {"send_email"}, approve=True).call("send_email", {"to": "x", "body": "b"})
        == "sent"
    )
    assert outbox == ["x: b"]


def test_business_rule_validation_runs_before_approval(env: tuple[Path, list[str]]) -> None:
    ex = executor(env, {"refund"}, approve=True)
    with pytest.raises(ValueError):
        ex.call("refund", {"amount": 5000})
    assert ex.call("refund", {"amount": 20}) == "refunded 20"


def test_timeout_and_audit(env: tuple[Path, list[str]]) -> None:
    ex = executor(env, {"slow", "read_file"})
    with pytest.raises(TimeoutError):
        ex.call("slow", {"seconds": 1.0})
    ex.call("read_file", {"path": "notes.txt"})
    assert [(a.tool, a.outcome) for a in ex.audit] == [
        ("slow", "error: TimeoutError"),
        ("read_file", "ok"),
    ]
