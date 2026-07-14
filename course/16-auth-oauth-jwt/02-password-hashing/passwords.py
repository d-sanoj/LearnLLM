"""A user store with Argon2id hashing (pwdlib), timing-safe lookups and rehash on login."""

from __future__ import annotations

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher


def make_hasher(memory_cost: int = 65536, time_cost: int = 3) -> PasswordHash:
    return PasswordHash((Argon2Hasher(memory_cost=memory_cost, time_cost=time_cost),))


class UserStore:
    def __init__(self, hasher: PasswordHash) -> None:
        self.hasher = hasher
        self.hashes: dict[str, str] = {}
        self._dummy = hasher.hash("dummy-password-for-timing")

    def register(self, username: str, password: str) -> None:
        if username in self.hashes:
            raise ValueError("username taken")
        if len(password) < 12:
            raise ValueError("password must be at least 12 characters")
        self.hashes[username] = self.hasher.hash(password)

    def authenticate(self, username: str, password: str) -> bool:
        stored = self.hashes.get(username)
        if stored is None:
            self.hasher.verify(password, self._dummy)  # same work for unknown users
            return False
        ok, updated = self.hasher.verify_and_update(password, stored)
        if ok and updated is not None:
            self.hashes[username] = updated
        return ok
