import pytest

from messages import build_messages, to_payload, trim_history, validate

SYSTEM = "You are a support assistant for an internal IT help desk."


def test_build_with_history():
    history = [
        {"role": "user", "content": "My VPN fails"},
        {"role": "assistant", "content": "Office or home?"},
    ]
    msgs = build_messages(SYSTEM, history, "Home")
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]


@pytest.mark.parametrize(
    "bad",
    [
        [],
        [{"role": "assistant", "content": "hi"}],
        [{"role": "user", "content": "a"}, {"role": "user", "content": "b"}],
        [{"role": "user", "content": "  "}],
        [{"role": "user", "content": "a"}, {"role": "system", "content": "late"}],
        [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}],
    ],
)
def test_invalid_lists(bad):
    with pytest.raises(ValueError):
        validate(bad)


def test_trim_keeps_system_and_newest_turns():
    msgs = build_messages(
        "S",
        [
            {"role": "user", "content": "x" * 50},
            {"role": "assistant", "content": "y" * 50},
            {"role": "user", "content": "short"},
            {"role": "assistant", "content": "ok"},
        ],
        "latest",
    )
    trimmed = trim_history(msgs, max_chars=30)
    assert trimmed[0]["role"] == "system"
    assert [m["content"] for m in trimmed[1:]] == ["short", "ok", "latest"]
    validate(trimmed)


def test_trim_raises_when_latest_does_not_fit():
    with pytest.raises(ValueError):
        trim_history(build_messages(None, [], "z" * 100), max_chars=10)


def test_payload_shape():
    payload = to_payload(build_messages(SYSTEM, [], "Hi"), model="demo")
    assert payload["model"] == "demo" and payload["temperature"] == 0.2
    assert payload["messages"][1] == {"role": "user", "content": "Hi"}
