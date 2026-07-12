"""Principals, RBAC permissions and the 401-vs-403 decision."""

from __future__ import annotations

from dataclasses import dataclass, field

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "viewer": {"chat:read"},
    "member": {"chat:read", "chat:write"},
    "admin": {"chat:read", "chat:write", "usage:read", "keys:manage"},
}


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str] = field(default_factory=frozenset)


def permissions(principal: Principal) -> set[str]:
    perms: set[str] = set()
    for role in principal.roles:
        perms |= ROLE_PERMISSIONS.get(role, set())
    return perms


def check(principal: Principal | None, permission: str) -> int:
    """Return the HTTP status a server should answer with."""
    if principal is None:
        return 401
    return 200 if permission in permissions(principal) else 403
