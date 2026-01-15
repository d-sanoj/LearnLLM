import pytest
from pydantic import ValidationError

from settings import Settings, get_settings


def make(**kwargs):
    return Settings(_env_file=None, **kwargs)


def test_defaults():
    s = make()
    assert s.environment == "development" and s.request_timeout == 10.0


def test_environment_variables_override_defaults(monkeypatch):
    monkeypatch.setenv("APP_REQUEST_TIMEOUT", "5")
    monkeypatch.setenv("APP_DEBUG", "true")
    s = make()
    assert s.request_timeout == 5.0 and s.debug is True


def test_env_file_is_read_but_environment_wins(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("APP_REQUEST_TIMEOUT=7\nAPP_ENVIRONMENT=test\n")
    assert Settings(_env_file=env_file).request_timeout == 7.0
    monkeypatch.setenv("APP_REQUEST_TIMEOUT", "3")
    assert Settings(_env_file=env_file).request_timeout == 3.0


def test_secret_is_hidden_in_repr():
    s = make(api_key="super-secret")
    assert "super-secret" not in repr(s) and "super-secret" not in str(s)
    assert s.api_key.get_secret_value() == "super-secret"


def test_production_rules():
    with pytest.raises(ValidationError, match="api_key is required"):
        make(environment="production")
    with pytest.raises(ValidationError, match="debug must be off"):
        make(environment="production", api_key="k", debug=True)
    assert make(environment="production", api_key="k").environment == "production"


def test_invalid_values_fail_fast():
    with pytest.raises(ValidationError):
        make(request_timeout=0)


def test_get_settings_is_cached(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("APP_ENVIRONMENT", "test")
    assert get_settings() is get_settings()
    get_settings.cache_clear()
