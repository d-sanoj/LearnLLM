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


def test_retry_succeeds_after_transient_failures_with_backoff():
    calls, sleeps = [], []

    @retry(attempts=4, base_delay=1.0, sleep=sleeps.append)
    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise TransientError("rate limited")
        return "ok"

    assert flaky() == "ok"
    assert len(calls) == 3
    assert sleeps == [1.0, 2.0]


def test_retry_gives_up_and_adds_note():
    @retry(attempts=2, sleep=lambda s: None)
    def always():
        raise TransientError("down")

    with pytest.raises(TransientError) as info:
        always()
    assert "gave up after 2 attempts" in info.value.__notes__


def test_permanent_errors_are_not_retried():
    calls = []

    @retry(attempts=5, sleep=lambda s: None)
    def bad():
        calls.append(1)
        raise PermanentError("invalid key")

    with pytest.raises(PermanentError):
        bad()
    assert len(calls) == 1
