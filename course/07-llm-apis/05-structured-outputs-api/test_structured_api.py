import httpx
import pytest
from openai import OpenAI

from fake_server import API_KEY, BASE_URL, transport
from structured_api import Refused, TicketTriage, to_strict_schema, triage


@pytest.fixture
def client():
    return OpenAI(
        api_key=API_KEY, base_url=BASE_URL, http_client=httpx.Client(transport=transport())
    )


def test_strict_schema_requires_everything_and_forbids_extras():
    schema = to_strict_schema(TicketTriage)
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {"category", "priority", "summary", "needs_human"}


def test_parse_returns_pydantic_instance(client):
    result = triage(client, "My VPN is down")
    assert isinstance(result, TicketTriage)
    assert result.category == "access" and result.needs_human is True


def test_refusal_is_reported(client):
    with pytest.raises(Refused, match="can't help"):
        triage(client, "REFUSE this one")
