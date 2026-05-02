import pytest
from fastapi.testclient import TestClient

from qa.app import create_app

LEAVE = """# Leave policy

## Annual leave

Full-time employees receive 25 days of paid annual leave per year.

## Sick leave

A doctor's note is required after three consecutive sick days."""

EXPENSES = """# Expenses policy

## Meals

The daily meal allowance during business travel is 60 euros.

## Claims

Expense claims must be submitted within 30 days."""


@pytest.fixture
def client() -> TestClient:
    c = TestClient(create_app())
    docs = [{"name": "leave.md", "text": LEAVE}, {"name": "expenses.md", "text": EXPENSES}]
    assert c.post("/ingest", json={"documents": docs}).json() == {
        "leave.md": "added",
        "expenses.md": "added",
    }
    return c


def ask(c: TestClient, q: str) -> dict[str, object]:
    r = c.post("/ask", json={"question": q})
    assert r.status_code == 200
    data: dict[str, object] = r.json()
    return data


def test_answer_with_citation(client: TestClient) -> None:
    data = ask(client, "How many days of paid annual leave do employees receive?")
    assert "25 days" in str(data["answer"])
    assert data["refused"] is False
    assert data["citations"] == [
        {
            "doc": "leave.md",
            "section": "Annual leave",
            "text": "Full-time employees receive 25 days of paid annual leave per year.",
        }
    ]


def test_meal_question_cites_expenses(client: TestClient) -> None:
    data = ask(client, "What is the daily meal allowance?")
    assert "60 euros" in str(data["answer"])
    assert data["citations"][0]["doc"] == "expenses.md"  # type: ignore[index]


def test_unanswerable_is_refused(client: TestClient) -> None:
    data = ask(client, "Who is the chief executive?")
    assert data["refused"] is True
    assert data["citations"] == []


def test_reingest_is_idempotent_and_updates(client: TestClient) -> None:
    same = client.post("/ingest", json={"documents": [{"name": "leave.md", "text": LEAVE}]})
    assert same.json() == {"leave.md": "unchanged"}
    new = LEAVE.replace("25 days", "28 days")
    changed = client.post("/ingest", json={"documents": [{"name": "leave.md", "text": new}]})
    assert changed.json() == {"leave.md": "updated"}
    assert "28 days" in str(ask(client, "How many days of paid annual leave?")["answer"])


def test_validation(client: TestClient) -> None:
    assert client.post("/ask", json={"question": "x"}).status_code == 422
