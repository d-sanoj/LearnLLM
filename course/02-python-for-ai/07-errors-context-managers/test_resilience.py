import pytest

from resilience import AppError, PermanentError, TransientError, retry, timer


def test_hierarchy():
    assert issubclass(TransientError, AppError)
    assert issubclass(PermanentError, AppError)
    assert not issubclass(PermanentError, TransientError)


def test_timer_records_even_on_error():
    with pytest.raises(RuntimeError), timer() as t:
        raise RuntimeError("x")
    assert t.seconds >= 0.0
    assert isinstance(t.seconds, float)
