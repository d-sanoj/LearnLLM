import pytest

import support_platform
from support_platform.config import Settings


def test_package_imports() -> None:
    assert support_platform.__version__.count(".") == 2


def test_settings_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SP_ENV", "prod")
    monkeypatch.setenv("SP_RATE_LIMIT_PER_MINUTE", "120")
    s = Settings()
    assert s.env == "prod" and s.rate_limit_per_minute == 120
    assert Settings(refusal_threshold=0.5).refusal_threshold == 0.5
