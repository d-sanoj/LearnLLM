import pytest

from structured import (
    ExtractionFailed,
    TicketFields,
    extract_json,
    extract_with_retry,
    schema_prompt,
)

VALID = '{"summary": "VPN fails from home", "category": "access", "priority": "normal"}'


class ScriptedLLM:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, messages):
        self.calls.append(messages)
        return self.replies.pop(0)


def test_prompt_contains_schema():
    system = schema_prompt("text")[0]["content"]
    assert '"category"' in system and "JSON Schema" in system


def test_extract_json_from_fenced_and_chatty_output():
    assert extract_json(f"Sure! Here it is:\n```json\n{VALID}\n```") == VALID
    assert extract_json(f"Result: {VALID} Hope that helps") == VALID
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_valid_first_time():
    llm = ScriptedLLM([VALID])
    assert extract_with_retry(llm, "my vpn fails").category == "access"
    assert len(llm.calls) == 1


def test_repair_loop_sends_error_back():
    bad = '{"summary": "VPN", "category": "network", "priority": "normal"}'
    llm = ScriptedLLM(["I think it's access?", bad, VALID])
    result = extract_with_retry(llm, "my vpn fails")
    assert result == TicketFields.model_validate_json(VALID)
    assert len(llm.calls) == 3
    last_user = llm.calls[2][-1]["content"]
    assert "invalid" in last_user and "category" in last_user


def test_gives_up_after_attempts():
    llm = ScriptedLLM(["nope", "nope", "nope"])
    with pytest.raises(ExtractionFailed):
        extract_with_retry(llm, "x", attempts=3)
