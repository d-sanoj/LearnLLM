import httpx
import pytest

from fake_server import API_KEY, BASE_URL, transport
from raw_http import AuthError, BadRequest, ProviderError, RateLimited, chat


@pytest.fixture
def client():
    with httpx.Client(base_url=BASE_URL, transport=transport()) as c:
        yield c


def user(text):
    return [{"role": "user", "content": text}]


def test_successful_call_returns_text_and_usage(client):
    result = chat(client, API_KEY, "demo-model", user("hello there"), temperature=0)
    assert result.text == "Echo: hello there"
    assert result.finish_reason == "stop"
    assert result.prompt_tokens == 2 and result.completion_tokens == 3


def test_bad_key(client):
    with pytest.raises(AuthError, match="Incorrect API key"):
        chat(client, "wrong", "demo-model", user("hi"))


def test_rate_limit_carries_retry_after(client):
    with pytest.raises(RateLimited) as info:
        chat(client, API_KEY, "demo-model", user("RATE_LIMIT please"))
    assert info.value.retry_after == 2.0


def test_server_error(client):
    with pytest.raises(ProviderError):
        chat(client, API_KEY, "demo-model", user("SERVER_ERROR"))


def test_wrong_path_is_a_bad_request():
    with (
        httpx.Client(base_url="https://fake-llm.local/v2", transport=transport()) as c,
        pytest.raises(BadRequest),
    ):
        chat(c, API_KEY, "demo-model", user("hi"))
