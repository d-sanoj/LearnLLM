import copy
from pathlib import Path

from validate_compose import load, validate

DOC = load(Path(__file__).with_name("compose.yaml"))


def test_real_compose_is_valid() -> None:
    assert validate(DOC) == []
    assert (
        DOC["services"]["tickets"]["restart"] == "unless-stopped"
    )  # merged from the x-service anchor


def test_broken_variants() -> None:
    bad = copy.deepcopy(DOC)
    bad["services"]["tickets"]["ports"] = ["8001:8000"]
    bad["services"]["redis"]["image"] = "redis:latest"
    bad["services"]["gateway"]["environment"]["API_TOKEN"] = "hunter2"
    bad["services"]["gateway"]["environment"]["TRIAGE_URL"] = "http://triager:8000"
    bad["services"]["gateway"]["depends_on"]["tickets"] = {"condition": "service_started"}
    del bad["services"]["triage"]["healthcheck"]
    bad["services"]["redis"]["depends_on"] = {"gateway": {"condition": "service_healthy"}}
    bad["services"]["tickets"]["volumes"] = ["ghost:/data"]
    errors = "\n".join(validate(bad))
    for expected in (
        "tickets: only",
        "redis: pin",
        "API_TOKEN must come from a variable",
        "unknown service triager",
        "should wait for service_healthy",
        "triage: missing healthcheck",
        "cycle",
        "undeclared named volume ghost",
    ):
        assert expected in errors
