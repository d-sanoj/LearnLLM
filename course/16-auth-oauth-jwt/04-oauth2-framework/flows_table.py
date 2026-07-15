"""Choose an OAuth 2.0 grant for a client and validate requested scopes."""

from __future__ import annotations

from dataclasses import dataclass

LEGACY = {"implicit", "password"}


@dataclass(frozen=True)
class Client:
    kind: str  # "web_server", "spa", "mobile", "cli_device", "service"
    acts_for_user: bool = True


def choose_grant(client: Client) -> str:
    if not client.acts_for_user:
        if client.kind != "service":
            raise ValueError("only backend services may act without a user")
        return "client_credentials"
    if client.kind == "cli_device":
        return "device_code"
    if client.kind in {"web_server", "spa", "mobile"}:
        return "authorization_code+pkce"
    raise ValueError(f"unknown client kind: {client.kind}")


def is_confidential(client: Client) -> bool:
    return client.kind in {"web_server", "service"}


def validate_grant(grant: str) -> None:
    if grant in LEGACY:
        raise ValueError(f"{grant} grant is discouraged by the OAuth 2.0 security BCP")


def granted_scopes(requested: set[str], allowed: set[str]) -> set[str]:
    """Grant the intersection; refuse if nothing requested is allowed."""
    granted = requested & allowed
    if requested and not granted:
        raise PermissionError("invalid_scope")
    return granted
