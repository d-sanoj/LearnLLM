import pytest
from pydantic import ValidationError

from chat_models import ChatMessage, ChatRequest


def test_valid_request_and_defaults():
    req = ChatRequest.model_validate({"messages": [{"role": "user", "content": "hi"}]})
    assert req.temperature == 0.7
    assert req.model == "demo-model"


def test_json_round_trip():
    req = ChatRequest.model_validate_json(
        '{"messages":[{"role":"user","content":"hello"}],"temperature":1}'
    )
    assert ChatRequest.model_validate_json(req.model_dump_json()) == req


def test_lax_mode_coerces_numbers():
    assert (
        ChatRequest.model_validate(
            {"messages": [{"role": "user", "content": "x"}], "temperature": "1.5"}
        ).temperature
        == 1.5
    )


def test_errors_have_locations():
    with pytest.raises(ValidationError) as info:
        ChatRequest.model_validate(
            {"messages": [{"role": "robot", "content": "x"}], "temperature": 3}
        )
    locs = {tuple(e["loc"]) for e in info.value.errors()}
    assert ("messages", 0, "role") in locs
    assert ("temperature",) in locs


def test_blank_content_and_last_role():
    with pytest.raises(ValidationError):
        ChatMessage(role="user", content="   ")
    with pytest.raises(ValidationError, match="last message"):
        ChatRequest(messages=[ChatMessage(role="assistant", content="hello")])


def test_json_schema_lists_roles():
    schema = ChatMessage.model_json_schema()
    assert schema["properties"]["role"]["enum"] == ["system", "user", "assistant", "tool"]
    assert schema["required"] == ["role", "content"]
