"""A static Dockerfile linter for the practices in this lesson."""

from __future__ import annotations

import re
from pathlib import Path


def instructions(text: str) -> list[tuple[str, str]]:
    """Return (INSTRUCTION, arguments) pairs, joining backslash continuations."""
    out: list[tuple[str, str]] = []
    buf = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not buf and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            buf += line[:-1].strip() + " "
            continue
        buf += line
        word, _, rest = buf.partition(" ")
        out.append((word.upper(), rest.strip()))
        buf = ""
    return out


def lint(text: str) -> list[str]:
    ins = instructions(text)
    errors: list[str] = []
    froms = [a for i, a in ins if i == "FROM"]
    for image in froms:
        ref = image.split()[0]
        if "@sha256:" in ref:
            continue
        tag = ref.rsplit(":", 1)[1] if ":" in ref.split("/")[-1] else ""
        if not tag or tag == "latest" or not re.match(r"\d+\.\d+\.\d+", tag):
            errors.append(f"FROM {ref}: pin a full version tag or digest")
    if len(froms) < 2:
        errors.append("use a multi-stage build")
    users = [a for i, a in ins if i == "USER"]
    if not users or users[-1].split(":")[0] in {"root", "0"}:
        errors.append("final stage must switch to a non-root USER")
    if not any(i == "HEALTHCHECK" for i, _ in ins):
        errors.append("add a HEALTHCHECK")
    for i, a in ins:
        if i == "ADD" and not a.startswith(("http://", "https://")):
            errors.append("use COPY instead of ADD for local files")
        if i == "RUN" and "pip install" in a and "--no-cache-dir" not in a:
            errors.append("pip install without --no-cache-dir")
        if i == "RUN" and "apt-get install" in a:
            if "--no-install-recommends" not in a:
                errors.append("apt-get install without --no-install-recommends")
            if "rm -rf /var/lib/apt/lists" not in a:
                errors.append("apt-get lists not cleaned in the same layer")
    cmds = [a for i, a in ins if i in {"CMD", "ENTRYPOINT"}]
    if not cmds or not cmds[-1].startswith("["):
        errors.append("use exec-form CMD/ENTRYPOINT")
    copies = [n for n, (i, a) in enumerate(ins) if i == "COPY" and "--from" not in a]
    req = [n for n in copies if "requirements" in ins[n][1]]
    code = [n for n in copies if "requirements" not in ins[n][1]]
    if req and code and min(code) < min(req):
        errors.append("copy requirements and install before copying code")
    return errors


def lint_file(path: str | Path) -> list[str]:
    return lint(Path(path).read_text())


if __name__ == "__main__":
    here = Path(__file__).parent
    for f in sorted(here.glob("Dockerfile.*")):
        print(f.name, lint_file(f) or "ok")
