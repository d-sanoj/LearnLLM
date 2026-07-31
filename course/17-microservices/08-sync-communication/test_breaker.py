import httpx
import pytest
from pytest_httpx import HTTPXMock

from breaker import CircuitBreaker, CircuitOpen
from client import get_json, make_client

URL = "http://tickets.local/tickets/1"


def test_retries_503_then_succeeds(httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=URL, status_code=503)
    httpx_mock.add_response(url=URL, json={"id": 1})
    with make_client("http://tickets.local") as c:
        assert get_json(c, "/tickets/1", initial=0.001, max_wait=0.01) == {"id": 1}
    assert len(httpx_mock.get_requests()) == 2


def test_no_retry_on_client_error(httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_response(url=URL, status_code=400)
    with make_client("http://tickets.local") as c, pytest.raises(httpx.HTTPStatusError):
        get_json(c, "/tickets/1", initial=0.001)
    assert len(httpx_mock.get_requests()) == 1


def test_gives_up_after_attempts(httpx_mock: HTTPXMock) -> None:
    httpx_mock.add_exception(httpx.ConnectError("refused"), url=URL, is_reusable=True)
    with make_client("http://tickets.local") as c, pytest.raises(httpx.ConnectError):
        get_json(c, "/tickets/1", attempts=3, initial=0.001, max_wait=0.01)
    assert len(httpx_mock.get_requests()) == 3


class Clock:
    t = 0.0

    def __call__(self) -> float:
        return self.t


def test_breaker_states() -> None:
    clock = Clock()
    cb = CircuitBreaker(failure_threshold=2, reset_timeout=10, clock=clock)

    def fail() -> int:
        raise ConnectionError("down")

    for _ in range(2):
        with pytest.raises(ConnectionError):
            cb.call(fail)
    assert cb.state == "open"
    with pytest.raises(CircuitOpen):
        cb.call(lambda: 1)
    clock.t = 10
    assert cb.state == "half_open"
    with pytest.raises(ConnectionError):
        cb.call(fail)  # trial fails -> open again
    assert cb.state == "open"
    clock.t = 25
    assert cb.call(lambda: 42) == 42
    assert cb.state == "closed" and cb.failures == 0
