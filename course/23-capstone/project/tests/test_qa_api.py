import json

import pytest
from fastapi.testclient import TestClient

from support_platform.api.qa import REFUSAL, RejectedInput
from support_platform.app import Container, build_container, create_app


@pytest.fixture
def container() -> Container:
    return build_container()


@pytest.fixture
def client(container: Container) -> TestClient:
    return TestClient(create_app(container))


def auth(container: Container, tenant: str = "acme", role: str = "customer") -> dict[str, str]:
    return {
        "Authorization": f"Bearer {container.provider.issue('u1', tenant, role, 'ana@example.com')}"
    }
