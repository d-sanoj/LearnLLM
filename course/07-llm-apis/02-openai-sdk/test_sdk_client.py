import httpx
import openai
import pytest

from fake_server import API_KEY, BASE_URL, transport
from sdk_client import ask, make_client


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", API_KEY)
    monkeypatch.setenv("OPENAI_BASE_URL", BASE_URL)
    monkeypatch.setenv("LLM_MODEL", "support-model")


def test_ask_returns_text_usage_and_configured_model(env):
    client = make_client(httpx.Client(transport=transport()))
    answer = ask(client, "reset my password", system="Be brief.")
    assert answer.text == "Echo: reset my password"
    assert answer.model == "support-model"
    assert answer.total_tokens > 0


def test_bad_key_raises_typed_error(env, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "wrong")
    client = make_client(httpx.Client(transport=transport()))
    with pytest.raises(openai.AuthenticationError):
        ask(client, "hi")


def test_rate_limit_error_type_without_retries(env):
    client = make_client(httpx.Client(transport=transport()), max_retries=0)
    with pytest.raises(openai.RateLimitError) as info:
        ask(client, "RATE_LIMIT")
    assert info.value.status_code == 429


def test_missing_key_fails_fast(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(KeyError):
        make_client()
