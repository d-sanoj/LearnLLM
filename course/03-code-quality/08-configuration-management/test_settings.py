import pytest
from pydantic import ValidationError

from settings import Settings, get_settings


def make(**kwargs):
    return Settings(_env_file=None, **kwargs)


def test_defaults():
    s = make()
    assert s.environment == "development" and s.request_timeout == 10.0
