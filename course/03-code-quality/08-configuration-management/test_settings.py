import pytest
from pydantic import ValidationError

from settings import Settings, get_settings


def make(**kwargs):
    return Settings(_env_file=None, **kwargs)
