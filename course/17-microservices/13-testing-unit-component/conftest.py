import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
for lesson in ("05-gateway-service", "06-ticket-service", "07-triage-service"):
    path = str(HERE.parent / lesson)
    if path not in sys.path:
        sys.path.insert(0, path)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
