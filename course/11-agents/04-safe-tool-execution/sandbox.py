"""Safe tool execution: allow-lists, validation, timeouts, approvals and audit."""

from __future__ import annotations

import concurrent.futures as cf
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

Approver = Callable[[str, dict[str, Any]], bool]


class ToolDenied(Exception):
    pass


@dataclass
class ToolDef:
    fn: Callable[..., Any]
    side_effect: bool = False
    validate: Callable[[dict[str, Any]], None] | None = None
    timeout_s: float = 2.0


@dataclass
class AuditEntry:
    tool: str
    args: dict[str, Any]
    outcome: str


@dataclass
class SafeExecutor:
    tools: dict[str, ToolDef]
    allowed: set[str]
    approver: Approver = lambda name, args: False  # noqa: E731
    audit: list[AuditEntry] = field(default_factory=list)

    def call(self, name: str, args: dict[str, Any]) -> Any:
        try:
            result = self._call(name, args)
        except Exception as e:
            self.audit.append(AuditEntry(name, args, f"error: {type(e).__name__}"))
            raise
        self.audit.append(AuditEntry(name, args, "ok"))
        return result

    def _call(self, name: str, args: dict[str, Any]) -> Any:
        if name not in self.allowed or name not in self.tools:
            raise ToolDenied(f"tool {name!r} is not allowed")
        tool = self.tools[name]
        if tool.validate:
            tool.validate(args)
        if tool.side_effect and not self.approver(name, args):
            raise ToolDenied(f"approval refused for {name}")
        pool = cf.ThreadPoolExecutor(max_workers=1)
        future = pool.submit(tool.fn, **args)
        try:
            return future.result(timeout=tool.timeout_s)
        except cf.TimeoutError:
            raise TimeoutError(f"{name} exceeded {tool.timeout_s}s") from None
        finally:
            pool.shutdown(wait=False, cancel_futures=True)


def confined_path(base: Path) -> Callable[[dict[str, Any]], None]:
    def check(args: dict[str, Any]) -> None:
        target = (base / str(args.get("path", ""))).resolve()
        if not target.is_relative_to(base.resolve()):
            raise ToolDenied("path escapes the allowed directory")

    return check


def make_tools(base: Path, outbox: list[str]) -> dict[str, ToolDef]:
    def read_file(path: str) -> str:
        return (base / path).read_text()

    def send_email(to: str, body: str) -> str:
        outbox.append(f"{to}: {body}")
        return "sent"

    def slow(seconds: float) -> str:
        time.sleep(seconds)
        return "done"

    def amount_rule(args: dict[str, Any]) -> None:
        if not 0 < float(args.get("amount", 0)) <= 500:
            raise ValueError("refund amount must be between 0 and 500")

    return {
        "read_file": ToolDef(read_file, validate=confined_path(base)),
        "send_email": ToolDef(send_email, side_effect=True),
        "refund": ToolDef(
            lambda amount: f"refunded {amount}", side_effect=True, validate=amount_rule
        ),
        "slow": ToolDef(slow, timeout_s=0.2),
    }
