import pytest

from passwords import UserStore, make_hasher

FAST = {"memory_cost": 1024, "time_cost": 1}


def test_register_and_authenticate() -> None:
    store = UserStore(make_hasher(**FAST))
    store.register("ada", "correct horse battery")
    assert store.authenticate("ada", "correct horse battery")
    assert not store.authenticate("ada", "wrong password!!")
    assert not store.authenticate("nobody", "correct horse battery")
    assert store.hashes["ada"].startswith("$argon2id$")


def test_salts_differ_and_rules() -> None:
    store = UserStore(make_hasher(**FAST))
    store.register("a", "same password 123")
    store.register("b", "same password 123")
    assert store.hashes["a"] != store.hashes["b"]
    with pytest.raises(ValueError):
        store.register("a", "another password")
    with pytest.raises(ValueError):
        store.register("c", "short")


def test_rehash_when_parameters_increase() -> None:
    store = UserStore(make_hasher(**FAST))
    store.register("ada", "correct horse battery")
    old = store.hashes["ada"]
    store.hasher = make_hasher(memory_cost=2048, time_cost=2)
    assert store.authenticate("ada", "correct horse battery")
    assert store.hashes["ada"] != old
    assert "m=2048,t=2" in store.hashes["ada"]
