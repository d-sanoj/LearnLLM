import re
from pathlib import Path

import yaml

from support_platform.app import create_app

PROJECT = Path(__file__).resolve().parents[1]
DOCKERFILE = (PROJECT / "docker" / "Dockerfile").read_text()
COMPOSE = yaml.safe_load((PROJECT / "docker" / "compose.yaml").read_text())


def instructions(text: str) -> list[tuple[str, str]]:
    joined = re.sub(r"\\\n\s*", " ", text)
    return [
        (line.split(None, 1)[0].upper(), line.split(None, 1)[1])
        for line in joined.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def test_images_pinned_and_non_root() -> None:
    ins = instructions(DOCKERFILE)
    images = [v.split()[0] for k, v in ins if k == "FROM"] + re.findall(
        r"--from=([\w./-]+:[\w.-]+)", DOCKERFILE
    )
    assert images and all(":" in i and not i.endswith(":latest") for i in images)
    runtime = ins[[i for i, (k, _) in enumerate(ins) if k == "FROM"][-1] :]
    users = [v for k, v in runtime if k == "USER"]
    assert users and users[-1] not in ("root", "0")


def test_runtime_contract_matches_app() -> None:
    ins = dict(instructions(DOCKERFILE)[::-1])  # last occurrence wins
    assert ins["EXPOSE"] == "8000"
    assert "/healthz" in ins["HEALTHCHECK"]
    assert "support_platform.app:create_app" in ins["CMD"] and "--factory" in ins["CMD"]
    paths = {getattr(r, "path", "") for r in create_app().routes}
    assert "/healthz" in paths


def test_copy_sources_exist() -> None:
    for kind, value in instructions(DOCKERFILE):
        if kind == "COPY" and not value.startswith("--from"):
            *sources, _dest = value.split()
            assert all((PROJECT / s).exists() for s in sources), value


def test_compose() -> None:
    api = COMPOSE["services"]["api"]
    assert (PROJECT / "docker" / api["build"]["context"] / api["build"]["dockerfile"]).exists()
    assert "healthcheck" in api and api["ports"] == ["8000:8000"]
    for key, value in api["environment"].items():
        assert not re.search(r"(KEY|SECRET|TOKEN|PASSWORD)", key), f"{key} must come from .env"
        assert isinstance(value, str)
    prom = COMPOSE["services"]["prometheus"]
    assert not prom["image"].endswith(":latest")
    assert (PROJECT / "docker" / "prometheus.yml").exists()
