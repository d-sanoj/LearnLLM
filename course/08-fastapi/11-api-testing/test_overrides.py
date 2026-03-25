import json
import os
from pathlib import Path

from app import app, current_user

SNAPSHOT = Path(__file__).with_name("openapi_snapshot.json")


def test_other_users_cannot_see_ticket(client):
    ticket_id = client.post("/tickets", json={"title": "Ada's laptop"}).json()["id"]
    app.dependency_overrides[current_user] = lambda: "bob"
    assert client.get(f"/tickets/{ticket_id}").status_code == 404


def test_anonymous_cannot_create(client):
    app.dependency_overrides[current_user] = lambda: "anonymous"
    assert client.post("/tickets", json={"title": "Sneaky"}).status_code == 401


def test_openapi_matches_snapshot(client):
    live = client.get("/openapi.json").json()
    if os.environ.get("UPDATE_SNAPSHOT") == "1":
        SNAPSHOT.write_text(json.dumps(live, indent=2, sort_keys=True) + "\n")
    assert live == json.loads(SNAPSHOT.read_text()), (
        "API contract changed: review and regenerate the snapshot"
    )
