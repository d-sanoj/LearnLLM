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
