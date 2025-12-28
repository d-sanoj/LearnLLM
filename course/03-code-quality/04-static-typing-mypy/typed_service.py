"""A small strictly typed service layer."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    id: int
    name: str
    email: str | None = None


USERS = {1: User(1, "Ada", "ada@example.com"), 2: User(2, "Grace")}


def find_user(user_id: int) -> User | None:
    return USERS.get(user_id)


def email_domain(user: User) -> str:
    if user.email is None:
        raise ValueError(f"user {user.id} has no email")
    return user.email.split("@", 1)[1]


def display_name(user_id: int) -> str:
    user = find_user(user_id)
    return user.name if user else "unknown"


def total_length(names: list[str]) -> int:
    return sum(len(n) for n in names)
