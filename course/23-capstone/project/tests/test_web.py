import pytest
from fastapi.testclient import TestClient

from support_platform.app import Container, build_container, create_app
from support_platform.config import Settings


@pytest.fixture
def container() -> Container:
    return build_container()


def test_chat_flow(container: Container) -> None:
    client = TestClient(create_app(container))
    assert "Please sign in" in client.get("/").text
    assert client.post("/chat", data={"question": "How do I reset my password?"}).status_code == 401
    client.get("/login?role=customer")
    page = client.post("/chat", data={"question": "How do I reset my password?"})
    assert page.status_code == 200
    assert (
        "Forgot password" in page.text
        and "Account &gt; Password reset (help/account.md)" in page.text
    )
    page = client.post("/chat", data={"question": "What does error E-1042 mean?"})
    assert page.text.count('class="msg user"') == 2  # conversation persisted across requests


def test_autoescape_and_csrf(container: Container) -> None:
    client = TestClient(create_app(container))
    client.get("/login?role=customer")
    page = client.post("/chat", data={"question": "<script>alert(1)</script> refunds?"})
    assert "<script>alert(1)</script>" not in page.text and "&lt;script&gt;" in page.text
    evil = client.post(
        "/chat", data={"question": "refunds?"}, headers={"Origin": "https://evil.example.net"}
    )
    assert evil.status_code == 403


def test_admin_page_and_dev_login_guard(container: Container) -> None:
    owner = container.repo.add_user("acme", "x@example.com")
    container.repo.create_ticket(
        "acme", owner.id, "Parcel <late>", "where is it", category="shipping"
    )
    client = TestClient(create_app(container))
    client.get("/login?role=customer")
    assert client.get("/admin/tickets").status_code == 403
    client.get("/login?role=agent")
    page = client.get("/admin/tickets").text
    assert "Parcel &lt;late&gt;" in page and "open: 1" in page
    prod = TestClient(create_app(build_container(Settings(env="prod"))))
    assert prod.get("/login?role=admin").status_code == 404
