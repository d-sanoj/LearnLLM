import pytest

from http_semantics import (
    check_resource_path,
    conditional_get,
    etag_for,
    is_idempotent,
    is_safe,
    status_class,
)


@pytest.mark.parametrize(
    ("method", "safe", "idempotent"),
    [
        ("GET", True, True),
        ("put", False, True),
        ("DELETE", False, True),
        ("POST", False, False),
        ("PATCH", False, False),
    ],
)
def test_method_properties(method, safe, idempotent):
    assert is_safe(method) is safe and is_idempotent(method) is idempotent


def test_status_classes():
    assert (
        status_class(201) == "success"
        and status_class(422) == "client error"
        and status_class(503) == "server error"
    )
    with pytest.raises(ValueError):
        status_class(42)


def test_resource_paths():
    assert check_resource_path("/v1/tickets/{ticket_id}/comments") == []
    assert check_resource_path("/v1/getTickets") == [
        "verb in path: getTickets",
        "use lowercase kebab-case: getTickets",
    ]
    assert check_resource_path("/v1/ticket_types") == ["use lowercase kebab-case: ticket_types"]


def test_conditional_get_returns_304_when_unchanged():
    body = b'{"id": 1}'
    status, _, headers = conditional_get(body, None)
    assert status == 200 and headers["ETag"] == etag_for(body)
    status, payload, _ = conditional_get(body, headers["ETag"])
    assert status == 304 and payload == b""
    assert conditional_get(b'{"id": 2}', headers["ETag"])[0] == 200
