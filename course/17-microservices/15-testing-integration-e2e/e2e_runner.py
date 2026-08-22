"""Start the platform's services as local processes for end-to-end tests."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import TracebackType

import httpx

LESSONS = Path(__file__).resolve().parent.parent
SERVICES = {
    "tickets": ("06-ticket-service", "tickets.app:app_from_env"),
    "triage": ("07-triage-service", "triage.app:app_from_env"),
    "gateway": ("05-gateway-service", "gateway.app:app_from_env"),
}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class Platform:
    def __init__(self, startup_timeout: float = 20.0) -> None:
        self.timeout = startup_timeout
        self.ports = {name: free_port() for name in SERVICES}
        self.procs: dict[str, subprocess.Popen[bytes]] = {}
        self.logs: dict[str, Path] = {}
        self.tmp = tempfile.mkdtemp(prefix="e2e-")

    def url(self, name: str) -> str:
        return f"http://127.0.0.1:{self.ports[name]}"

    def start(self, name: str) -> None:
        lesson, factory = SERVICES[name]
        env = {
            **os.environ,
            "TICKETS_URL": self.url("tickets"),
            "TRIAGE_URL": self.url("triage"),
            "TICKETS_DB": f"{self.tmp}/tickets.db",
        }
        log = Path(self.tmp) / f"{name}.log"
        self.logs[name] = log
        cmd = [
            sys.executable,
            "-m",
            "uvicorn",
            "--factory",
            factory,
            "--app-dir",
            str(LESSONS / lesson),
            "--host",
            "127.0.0.1",
            "--port",
            str(self.ports[name]),
            "--log-level",
            "warning",
        ]
        self.procs[name] = subprocess.Popen(
            cmd, env=env, stdout=log.open("wb"), stderr=subprocess.STDOUT
        )
        self.wait_healthy(name)

    def wait_healthy(self, name: str) -> None:
        deadline = time.monotonic() + self.timeout
        while time.monotonic() < deadline:
            if self.procs[name].poll() is not None:
                raise RuntimeError(f"{name} exited early:\n{self.logs[name].read_text()}")
            try:
                if httpx.get(f"{self.url(name)}/healthz", timeout=0.5).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.1)
        raise TimeoutError(f"{name} not healthy:\n{self.logs[name].read_text()}")

    def stop(self, name: str) -> None:
        proc = self.procs.pop(name, None)
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()

    def __enter__(self) -> Platform:
        try:
            for name in SERVICES:
                self.start(name)
        except Exception:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(
        self, et: type[BaseException] | None, ev: BaseException | None, tb: TracebackType | None
    ) -> None:
        for name in list(self.procs):
            self.stop(name)
        if et is not None:
            for name, log in self.logs.items():
                print(f"--- {name} log ---\n{log.read_text() if log.exists() else ''}")
