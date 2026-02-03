import json

import pytest

import mini_router
from mini_router import Router


@pytest.fixture(autouse=True)
def reset_tickets():
    saved = dict(mini_router.TICKETS)
    yield
    mini_router.TICKETS.clear()
    mini_router.TICKETS.update(saved)


def test_path_parameters_are_extracted():
    router = Router()

    @router.get("/users/{user_id}/posts/{post_id}")
    def handler(user_id, post_id):
        return {"u": user_id, "p": post_id}

    response = router.dispatch("GET", "/users/7/posts/9")
    assert json.loads(response.body) == {"u": "7", "p": "9"}


def test_404_and_405():
    router = Router()
    router.get("/ping")(lambda: {"ok": True})
    assert router.dispatch("GET", "/nope").status == 404
    assert router.dispatch("POST", "/ping").status == 405
    assert router.dispatch("get", "/ping").status == 200


def test_ticket_controllers():
    router = mini_router.router
    found = router.dispatch("GET", "/tickets/1")
    assert found.status == 200 and json.loads(found.body)["title"] == "Printer jammed"
    assert router.dispatch("GET", "/tickets/42").status == 404


def test_create_ticket_validates_input():
    router = mini_router.router
    assert router.dispatch("POST", "/tickets", {"title": " "}).status == 422
    created = router.dispatch("POST", "/tickets", {"title": "VPN down"})
    assert created.status == 201
    assert json.loads(created.body) == {"id": 2, "title": "VPN down"}
    assert router.dispatch("GET", "/tickets/2").status == 200


def test_render_variants():
    assert mini_router.render([1, 2]).body == "[1, 2]"
    assert mini_router.render((201, {"a": 1})).status == 201
    response = mini_router.Response(204, "")
    assert mini_router.render(response) is response
