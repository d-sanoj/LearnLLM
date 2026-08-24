from pathlib import Path

import pytest

from lint_dockerfiles import instructions, lint, lint_file

HERE = Path(__file__).parent

BAD = """FROM python:latest
WORKDIR /app
ADD . /app
RUN pip install -r requirements.txt
RUN apt-get update && apt-get install -y curl
CMD uvicorn app:app
"""


@pytest.mark.parametrize("name", ["Dockerfile.tickets", "Dockerfile.triage", "Dockerfile.gateway"])
def test_real_dockerfiles_pass(name: str) -> None:
    assert lint_file(HERE / name) == []


def test_bad_dockerfile_breaks_every_rule() -> None:
    errors = "\n".join(lint(BAD))
    for expected in (
        "pin a full version",
        "multi-stage",
        "non-root USER",
        "HEALTHCHECK",
        "COPY instead of ADD",
        "--no-cache-dir",
        "--no-install-recommends",
        "lists not cleaned",
        "exec-form",
    ):
        assert expected in errors


def test_continuations_joined_and_dockerignore() -> None:
    ins = instructions("RUN a \\\n  && b\n# c\nUSER app\n")
    assert ins == [("RUN", "a && b"), ("USER", "app")]
    ignore = (HERE / ".dockerignore").read_text().split()
    assert {".git", ".venv", ".env"} <= set(ignore)
