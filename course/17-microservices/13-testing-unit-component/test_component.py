import httpx
import pytest
from gateway.app import create_app as gateway_app
from tickets.app import create_app as tickets_app
from tickets.repo import MemoryRepo
from triage.app import create_app as triage_app
from triage.classifier import KeywordFakeLLM

pytestmark = pytest.mark.anyio
NEW = {"customer": "acme", "subject": "Login broken", "body": "password reset email never arrives"}


def client_for(app: object) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")  # type: ignore[arg-type]
