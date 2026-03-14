import httpx
import pytest
import respx

from resilience import PermanentHTTPError, TransientHTTPError, make_policy, post_json

URL = "https://api.example.test/v1/chat/completions"


@pytest.fixture
def sleeps():
    return []


@respx.mock
def test_retries_then_succeeds_and_honours_retry_after(sleeps):
    route = respx.post(URL).mock(
        side_effect=[
            httpx.Response(429, headers={"retry-after": "3"}),
            httpx.Response(503),
            httpx.Response(200, json={"ok": True}),
        ]
    )
    with httpx.Client() as client:
        result = post_json(client, URL, {"q": 1}, make_policy(sleep=sleeps.append))
    assert result == {"ok": True}
    assert route.call_count == 3
    assert sleeps[0] >= 3.0  # server hint wins over a short backoff
    assert 0 <= sleeps[1] <= 30.0


@respx.mock
def test_client_errors_are_not_retried(sleeps):
    route = respx.post(URL).mock(return_value=httpx.Response(400, text="bad request"))
    with httpx.Client() as client, pytest.raises(PermanentHTTPError):
        post_json(client, URL, {}, make_policy(sleep=sleeps.append))
    assert route.call_count == 1 and sleeps == []


@respx.mock
def test_timeouts_are_retried_and_attempts_are_capped(sleeps):
    route = respx.post(URL).mock(side_effect=httpx.ReadTimeout("slow"))
    with httpx.Client() as client, pytest.raises(TransientHTTPError):
        post_json(client, URL, {}, make_policy(attempts=3, sleep=sleeps.append))
    assert route.call_count == 3 and len(sleeps) == 2
