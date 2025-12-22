import pytest

from resilience import AppError, PermanentError, TransientError, retry, timer


def test_hierarchy():
    assert issubclass(TransientError, AppError)
    assert issubclass(PermanentError, AppError)
    assert not issubclass(PermanentError, TransientError)
