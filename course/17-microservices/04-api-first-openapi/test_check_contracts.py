from pathlib import Path

import pytest

from check_contracts import lint, load

CONTRACTS = sorted((Path(__file__).parent / "contracts").glob("*.yaml"))


@pytest.mark.parametrize("path", CONTRACTS, ids=lambda p: p.name)
def test_contracts_are_clean(path: Path) -> None:
    assert lint(load(path)) == []


def test_contracts_exist() -> None:
    assert {p.name for p in CONTRACTS} == {"tickets.yaml", "triage.yaml"}


def test_lint_catches_problems() -> None:
    doc = {
        "openapi": "3.0.3",
        "info": {},
        "paths": {
            "/a/{id}": {
                "get": {"operationId": "x", "responses": {"200": {"description": "ok"}}},
                "post": {
                    "operationId": "x",
                    "responses": {"404": {"$ref": "#/components/responses/Nope"}},
                },
            }
        },
    }
    errors = "\n".join(lint(doc))
    for expected in (
        "3.1.x",
        "info.version",
        "duplicate operationId",
        "no 2xx",
        "no documented error",
        "path parameter 'id' not declared",
        "unresolved $ref",
    ):
        assert expected in errors
