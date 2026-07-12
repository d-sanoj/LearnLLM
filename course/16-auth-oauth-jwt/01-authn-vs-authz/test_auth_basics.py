from auth_basics import Principal, check, permissions


def test_status_codes() -> None:
    viewer = Principal("u1", frozenset({"viewer"}))
    assert check(None, "chat:read") == 401
    assert check(viewer, "chat:read") == 200
    assert check(viewer, "chat:write") == 403


def test_roles_combine_and_unknown_roles_grant_nothing() -> None:
    p = Principal("u2", frozenset({"viewer", "member", "ghost"}))
    assert permissions(p) == {"chat:read", "chat:write"}
    assert check(Principal("u3", frozenset({"ghost"})), "chat:read") == 403
    assert "keys:manage" in permissions(Principal("a", frozenset({"admin"})))
