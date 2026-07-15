import pytest

from flows_table import Client, choose_grant, granted_scopes, is_confidential, validate_grant


def test_grant_choice() -> None:
    assert choose_grant(Client("spa")) == "authorization_code+pkce"
    assert choose_grant(Client("mobile")) == "authorization_code+pkce"
    assert choose_grant(Client("web_server")) == "authorization_code+pkce"
    assert choose_grant(Client("cli_device")) == "device_code"
    assert choose_grant(Client("service", acts_for_user=False)) == "client_credentials"
    with pytest.raises(ValueError):
        choose_grant(Client("spa", acts_for_user=False))


def test_confidentiality_and_legacy() -> None:
    assert is_confidential(Client("web_server")) and not is_confidential(Client("spa"))
    for grant in ("implicit", "password"):
        with pytest.raises(ValueError):
            validate_grant(grant)
    validate_grant("client_credentials")


def test_scopes() -> None:
    assert granted_scopes({"docs:read", "docs:delete"}, {"docs:read"}) == {"docs:read"}
    with pytest.raises(PermissionError):
        granted_scopes({"admin"}, {"docs:read"})
