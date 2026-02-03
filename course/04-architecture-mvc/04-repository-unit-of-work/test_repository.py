import pytest

from ticketsvc.models import Ticket
from ticketsvc.repository import InMemoryRepository, JsonFileRepository
from ticketsvc.uow import UnitOfWork


@pytest.fixture(params=["memory", "json"])
def repo(request, tmp_path):
    if request.param == "memory":
        return InMemoryRepository()
    return JsonFileRepository(tmp_path / "tickets.json")


# Contract tests: every repository must pass these.
def test_add_get_list(repo):
    repo.add(Ticket(2, "b"))
    repo.add(Ticket(1, "a"))
    assert repo.get(1).title == "a"
    assert [t.id for t in repo.list()] == [1, 2]
    assert repo.get(99) is None


def test_returned_objects_are_copies(repo):
    repo.add(Ticket(1, "a"))
    repo.get(1).title = "changed"
    assert repo.get(1).title == "a"


def test_add_replaces_same_id(repo):
    repo.add(Ticket(1, "a"))
    repo.add(Ticket(1, "a", status="closed"))
    assert repo.list() == [Ticket(1, "a", "closed")]


def test_unit_of_work_rolls_back_on_error(repo):
    repo.add(Ticket(1, "keep"))
    with pytest.raises(RuntimeError), UnitOfWork(repo):
        repo.add(Ticket(2, "temp"))
        repo.add(Ticket(1, "keep", status="closed"))
        raise RuntimeError("boom")
    assert [(t.id, t.status) for t in repo.list()] == [(1, "open")]


def test_unit_of_work_keeps_changes_on_success(repo):
    with UnitOfWork(repo):
        repo.add(Ticket(1, "a"))
    assert len(repo.list()) == 1


def test_json_repository_persists(tmp_path):
    path = tmp_path / "t.json"
    JsonFileRepository(path).add(Ticket(1, "persisted"))
    assert JsonFileRepository(path).get(1).title == "persisted"
    assert not path.with_suffix(".tmp").exists()
