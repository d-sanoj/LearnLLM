from pathlib import Path

from promote import apply_plan, drift, load_env, merge, promotion_plan, validate

ENVS = Path(__file__).parent / "envs"
DEV, PROD = load_env(ENVS / "dev.yaml"), load_env(ENVS / "prod.yaml")


def test_merge_is_deep_and_non_destructive() -> None:
    base = {"a": {"x": 1, "y": 2}, "b": 1}
    assert merge(base, {"a": {"y": 3}}) == {"a": {"x": 1, "y": 3}, "b": 1}
    assert base == {"a": {"x": 1, "y": 2}, "b": 1}
    assert PROD["services"]["triage"]["replicas"] == 4


def test_validation() -> None:
    assert validate(DEV, "dev") == []
    assert validate(PROD, "prod") == []
    bad = merge(
        PROD,
        {
            "services": {"triage": {"replicas": 1, "llm_api_key": "sk-live-123"}},
            "flags": {"debug_logging": True},
        },
    )
    errors = "\n".join(validate(bad, "prod"))
    assert (
        "secret:// references" in errors
        and "replicas must be >= 2" in errors
        and "debug_logging" in errors
    )


def test_drift_only_allowed_keys() -> None:
    assert drift(DEV, PROD) == []
    other = merge(PROD, {"services": {"tickets": {"image": "docker.io/someone/tickets"}}})
    assert drift(DEV, other) == ["services.tickets.image"]


def test_promotion_copies_tested_artifacts() -> None:
    plan = promotion_plan(DEV, PROD)
    assert plan["triage"] == {"version": ("1.2.0", "1.3.0-rc.2"), "prompt_version": (6, 7)}
    promoted = apply_plan(PROD, plan, release={"1.3.0-rc.2": "1.3.0"})
    assert promoted["services"]["triage"]["version"] == "1.3.0"
    assert promoted["services"]["triage"]["replicas"] == 4
    assert validate(promoted, "prod") == []
